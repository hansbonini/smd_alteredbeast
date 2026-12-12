"""Code and data logger built from the CPU hook events.

This is the evidence layer the disassembly workflow needs: which ROM bytes were
executed as 68000 instructions, which were read as data, and which Z80 bytes
were executed. It deliberately records classifications, never meanings: a byte
marked as data is not called a pointer, a string, or graphics.

The binary format is one flag byte per ROM byte, so a map can be committed,
diffed, and merged across runs. Flags are additive and idempotent.

`CDL_ROM_EXECUTED` marks the first byte of each executed instruction (the
hook reports the PC only), so executed bytes are instruction starts, not whole
instructions. Data reads and writes mark every byte of the access width.
"""
from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Iterable

from tools.common import (CDL_ROM_DATA_READ, CDL_ROM_DATA_WRITE,
                          CDL_ROM_EXECUTED, CDL_Z80_EXECUTED, flag_runs,
                          pack_cdl, unpack_cdl)

from .libretro import (HOOK_M68K_E, HOOK_M68K_R, HOOK_M68K_W, HOOK_Z80_E,
                       HOOK_NAMES, HookEvent)

@dataclass
class CdlReport:
    rom_size: int
    rom_executed: int
    rom_data: int
    rom_typed: int
    z80_executed: int
    unique_pcs: int
    hook_counts: dict[str, int]
    code_ranges: list[tuple[int, int]]
    data_ranges: list[tuple[int, int]]

    def to_dict(self) -> dict:
        return {
            "rom_size": self.rom_size,
            "rom_executed": self.rom_executed,
            "rom_data": self.rom_data,
            "rom_typed": self.rom_typed,
            "rom_coverage": round(self.rom_typed / self.rom_size, 6) if self.rom_size else 0.0,
            "z80_executed": self.z80_executed,
            "unique_pcs": self.unique_pcs,
            "hook_counts": dict(sorted(self.hook_counts.items())),
            "code_ranges": [list(item) for item in self.code_ranges],
            "data_ranges": [list(item) for item in self.data_ranges],
        }


class CdlMap:
    """Per-byte classification flags for one ROM and one Z80 address space."""

    def __init__(self, rom_size: int) -> None:
        if rom_size < 0:
            raise ValueError("rom_size must be non-negative")
        self.rom_size = rom_size
        self.rom = bytearray(rom_size)
        self.z80 = bytearray(0x10000)
        self.unique_pcs: set[int] = set()

    def mark_rom(self, address: int, flag: int) -> None:
        if 0 <= address < self.rom_size:
            self.rom[address] |= flag

    def mark_z80(self, address: int, flag: int) -> None:
        self.z80[address & 0xFFFF] |= flag

    def consume(self, event: HookEvent) -> None:
        address = event.address & 0xFFFFFF
        if event.kind == HOOK_M68K_E:
            self.mark_rom(address, CDL_ROM_EXECUTED)
            self.unique_pcs.add(address)
        elif event.kind == HOOK_M68K_R:
            # A word or long read covers every byte it touched, not only the first.
            for index in range(max(1, event.width)):
                self.mark_rom(address + index, CDL_ROM_DATA_READ)
        elif event.kind == HOOK_M68K_W:
            for index in range(max(1, event.width)):
                self.mark_rom(address + index, CDL_ROM_DATA_WRITE)
        elif event.kind == HOOK_Z80_E:
            self.mark_z80(event.address, CDL_Z80_EXECUTED)

    def merge(self, other: "CdlMap") -> None:
        if other.rom_size != self.rom_size:
            raise ValueError("cannot merge maps of different ROM sizes")
        for index, flag in enumerate(other.rom):
            self.rom[index] |= flag
        for index, flag in enumerate(other.z80):
            self.z80[index] |= flag
        self.unique_pcs |= other.unique_pcs

    @staticmethod
    def _ranges(flags: bytearray, mask: int) -> list[tuple[int, int]]:
        return flag_runs(flags, lambda value: value & mask)

    def report(self, hook_counts: Counter[str] | None = None) -> CdlReport:
        counts = Counter(hook_counts or {})
        executed = sum(1 for flag in self.rom if flag & CDL_ROM_EXECUTED)
        data = sum(1 for flag in self.rom if flag & CDL_ROM_DATA_READ)
        typed = sum(1 for flag in self.rom if flag)
        return CdlReport(
            rom_size=self.rom_size,
            rom_executed=executed,
            rom_data=data,
            rom_typed=typed,
            z80_executed=sum(1 for flag in self.z80 if flag),
            unique_pcs=len(self.unique_pcs),
            hook_counts={key: counts.get(key, 0) for key in sorted(set(HOOK_NAMES.values()) | set(counts))},
            code_ranges=self._ranges(self.rom, CDL_ROM_EXECUTED),
            data_ranges=self._ranges(self.rom, CDL_ROM_DATA_READ),
        )

    # -- persistence ------------------------------------------------------
    def to_bytes(self) -> bytes:
        return pack_cdl(self.rom, self.z80)

    @classmethod
    def from_bytes(cls, data: bytes) -> "CdlMap":
        rom, z80 = unpack_cdl(data)
        result = cls(len(rom))
        result.rom[:] = rom
        result.z80[:] = z80
        return result

    def save(self, path: str | Path) -> None:
        Path(path).write_bytes(self.to_bytes())

    @classmethod
    def load(cls, path: str | Path) -> "CdlMap":
        return cls.from_bytes(Path(path).read_bytes())

    def json(self) -> str:
        return json.dumps(self.report().to_dict(), indent=2, sort_keys=True)


class CdlRecorder:
    """Consumes hook events into a map, bounded counters and a bounded trace."""

    def __init__(self, rom_size: int, trace_length: int = 10000) -> None:
        self.map = CdlMap(rom_size)
        self.counts: Counter[str] = Counter()
        self.trace: deque[tuple[int, int, str]] = deque(maxlen=trace_length)
        self.frames_seen = 0

    def __call__(self, event: HookEvent) -> None:
        self.counts[event.name] += 1
        self.map.consume(event)
        self.frames_seen = max(self.frames_seen, event.frame + 1)
        if event.kind in (HOOK_M68K_E, HOOK_Z80_E):
            self.trace.append((event.frame, event.address, event.name))

    def report(self) -> CdlReport:
        return self.map.report(self.counts)

    def save(self, path: str | Path) -> None:
        self.map.save(path)

    def write_trace(self, path: str | Path) -> None:
        with Path(path).open("w", encoding="utf-8", newline="\n") as handle:
            handle.write("frame,address,event\n")
            for frame, address, name in self.trace:
                handle.write(f"{frame},0x{address:06X},{name}\n")


def merge_maps(paths: Iterable[str | Path]) -> CdlMap:
    """Combine several run maps into one cumulative classification."""
    iterator = iter(paths)
    first = CdlMap.load(next(iterator))
    for path in iterator:
        first.merge(CdlMap.load(path))
    return first
