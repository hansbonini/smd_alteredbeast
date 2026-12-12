"""Debug session over the libretro backend, aimed at disassembly work.

Granularity is one frame: the CPU hook reports events during a frame, and the
session stops after the frame in which a breakpoint or watchpoint fired. That
is sufficient for reproducible replay and evidence gathering; instruction-level
single stepping would require a core-side suspension hook and is deliberately
not claimed here.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from tools.common import sha1

from .cdl import CdlRecorder, CdlReport
from .libretro import (HOOK_M68K_E, HOOK_M68K_R, HOOK_M68K_W, LibretroCore,
                       HookEvent, RETRO_MEMORY_SYSTEM_RAM)


@dataclass(frozen=True)
class Hit:
    frame: int
    kind: str
    address: int
    detail: str


@dataclass(frozen=True)
class Breakpoint:
    pc: int
    label: str = ""

    def matches(self, event: HookEvent) -> bool:
        return event.kind == HOOK_M68K_E and (event.address & 0xFFFFFF) == self.pc


@dataclass(frozen=True)
class Watchpoint:
    address: int
    kinds: tuple[int, ...] = (HOOK_M68K_W,)
    value: int | None = None
    label: str = ""

    def matches(self, event: HookEvent) -> bool:
        if event.kind not in self.kinds:
            return False
        if (event.address & 0xFFFFFF) != (self.address & 0xFFFFFF):
            return False
        return self.value is None or event.value == self.value


class DebugSession:
    """A replayable, instrumented run of one game."""

    def __init__(self, core: LibretroCore, rom_size: int) -> None:
        self.core = core
        self.recorder = CdlRecorder(rom_size)
        self.breakpoints: list[Breakpoint] = []
        self.watchpoints: list[Watchpoint] = []
        self.hits: list[Hit] = []
        self.observers: list = []        # more hook consumers (tools.emulator.probes)
        self.frame_count = 0
        self._pending: list[Hit] = []
        self._stop = False

    # -- configuration ----------------------------------------------------
    def add_breakpoint(self, pc: int, label: str = "") -> Breakpoint:
        point = Breakpoint(pc & 0xFFFFFF, label)
        self.breakpoints.append(point)
        return point

    def add_watchpoint(
        self,
        address: int,
        *,
        on_read: bool = False,
        value: int | None = None,
        label: str = "",
    ) -> Watchpoint:
        kinds = (HOOK_M68K_W, HOOK_M68K_R) if on_read else (HOOK_M68K_W,)
        point = Watchpoint(address & 0xFFFFFF, kinds, value, label)
        self.watchpoints.append(point)
        return point

    def clear_points(self) -> None:
        self.breakpoints.clear()
        self.watchpoints.clear()
        self.hits.clear()

    # -- hook sink --------------------------------------------------------
    def _sink(self, event: HookEvent) -> None:
        self.recorder(event)
        for observer in self.observers:
            observer(event)
        for point in self.breakpoints:
            if point.matches(event):
                self._pending.append(
                    Hit(event.frame, "breakpoint", event.address & 0xFFFFFF,
                        point.label or f"pc 0x{event.address & 0xFFFFFF:06X}")
                )
        for point in self.watchpoints:
            if point.matches(event):
                self._pending.append(
                    Hit(event.frame, "watchpoint", event.address & 0xFFFFFF,
                        point.label or f"value 0x{event.value:X}")
                )

    # -- execution --------------------------------------------------------
    def run(
        self,
        frames: int,
        *,
        inputs: dict[int, dict[tuple[int, int, int, int], int]] | None = None,
        stop_on_hit: bool = True,
        frame_sink=None,
        audio_sink=None,
    ) -> dict[str, Any]:
        """Run up to `frames` frames, stopping after a frame with a hit."""
        executed = 0
        digests: list[int] = []
        for _offset in range(frames):
            self._pending = []
            result = self.core.run(
                1,
                inputs=inputs,
                frame_sink=frame_sink,
                hook_sink=self._sink,
                audio_sink=audio_sink,
                start_frame=self.frame_count,
            )
            digests.extend(result["digests"])
            self.frame_count += 1
            executed += 1
            if self._pending:
                for hit in self._pending:
                    if hit not in self.hits:
                        self.hits.append(hit)
                if stop_on_hit:
                    break
        return {
            "frames_executed": executed,
            "frame": self.frame_count,
            "digests": digests,
            "hits": [hit.__dict__ for hit in self.hits[-len(self._pending or []):]] if self._pending else [],
            "stopped": bool(self._pending and stop_on_hit),
        }

    # -- inspection -------------------------------------------------------
    def ram(self) -> bytes:
        return self.core.memory(RETRO_MEMORY_SYSTEM_RAM)

    def ram_hash(self) -> str:
        return sha1(self.ram(), upper=False)

    def save_state(self) -> bytes:
        return self.core.save_state()

    def load_state(self, data: bytes) -> None:
        self.core.load_state(data)
        self.hits.clear()
        self._pending = []

    def cdl_report(self) -> CdlReport:
        return self.recorder.report()

    def disassembly_feed(self) -> dict[str, Any]:
        """The evidence bundle consumed by the disassembly workflow."""
        report = self.cdl_report().to_dict()
        report["executed_pcs"] = sorted(self.recorder.map.unique_pcs)
        report["trace_tail"] = [
            {"frame": frame, "address": f"0x{address:06X}", "event": name}
            for frame, address, name in list(self.recorder.trace)[-200:]
        ]
        report["hits"] = [hit.__dict__ for hit in self.hits]
        report["ram_sha1"] = self.ram_hash()
        return report

    def write_evidence(self, directory: str | Path) -> dict[str, str]:
        """Write a CDL map, a coverage report and a trace to a directory."""
        root = Path(directory)
        root.mkdir(parents=True, exist_ok=True)
        paths = {
            "cdl": root / "run.cdl",
            "report": root / "cdl_report.json",
            "trace": root / "trace.csv",
            "evidence": root / "evidence.json",
        }
        self.recorder.save(paths["cdl"])
        paths["report"].write_text(
            json.dumps(self.cdl_report().to_dict(), indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        self.recorder.write_trace(paths["trace"])
        paths["evidence"].write_text(
            json.dumps(self.disassembly_feed(), indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        return {key: str(value) for key, value in paths.items()}
