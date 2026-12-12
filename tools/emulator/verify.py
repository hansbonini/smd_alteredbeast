"""Build-match gate, golden traces and library-wide verification.

The gate has two independent proofs:

1. Byte proof - rebuild the source and compare the image hash to the pinned
   original. A mismatch is an immediate failure; nothing is allowed to differ.
2. Behaviour proof - run the rebuilt image through the emulator with pinned
   inputs and compare per-frame digests, final RAM hash and CDL fingerprint
   against a committed golden trace. This catches a wrong dump and a toolchain
   change that a hash comparison alone cannot see.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import partial
import json
from pathlib import Path
import sys
from typing import Any

from tools.common import sha1 as _sha1

from .debug import DebugSession
from .libretro import LibretroCore, LibretroError, list_roms, region_options
from .video import VideoCapture, encode


sha1 = partial(_sha1, upper=False)


@dataclass(frozen=True)
class BuildResult:
    source_sha1: str
    original_sha1: str
    rebuilt_sha1: str
    size: int
    identical: bool
    first_difference: int | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_sha1": self.source_sha1,
            "original_sha1": self.original_sha1,
            "rebuilt_sha1": self.rebuilt_sha1,
            "size": self.size,
            "identical": self.identical,
            "first_difference": self.first_difference,
        }


def rebuild_and_compare(source: str, original: str | Path,
                        *, rom: bytes = b"", origin: int = 0) -> tuple[BuildResult, bytes]:
    """Assemble `source` and compare the image with the pinned original."""
    from tools.assembler import assemble
    from tools.common import first_difference

    source_path = Path(source)
    source_text = source_path.read_text(encoding="utf-8")
    original_bytes = Path(original).read_bytes()
    built = assemble(source_text, rom=rom, origin=origin).image
    result = BuildResult(
        source_sha1=sha1(source_text.encode("utf-8")),
        original_sha1=sha1(original_bytes),
        rebuilt_sha1=sha1(built),
        size=len(built),
        identical=built == original_bytes,
        first_difference=first_difference(built, original_bytes),
    )
    return result, built


@dataclass
class RunTrace:
    rom: str
    rom_sha1: str
    frames: int
    digests: list[int]
    audio_digest: int
    ram_sha1: str
    cdl_sha1: str
    cdl_report: dict[str, Any]
    video: str | None = None
    evidence: dict[str, str] = field(default_factory=dict)
    audio: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "rom": self.rom,
            "rom_sha1": self.rom_sha1,
            "frames": self.frames,
            "digests": self.digests,
            "audio_digest": self.audio_digest,
            "ram_sha1": self.ram_sha1,
            "cdl_sha1": self.cdl_sha1,
            "cdl_report": self.cdl_report,
            "video": self.video,
            "evidence": self.evidence,
            "audio": self.audio,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RunTrace":
        return cls(
            rom=data["rom"], rom_sha1=data["rom_sha1"], frames=data["frames"],
            digests=list(data["digests"]), audio_digest=data["audio_digest"],
            ram_sha1=data["ram_sha1"], cdl_sha1=data["cdl_sha1"],
            cdl_report=data.get("cdl_report", {}), video=data.get("video"),
            evidence=data.get("evidence", {}),
            audio=data.get("audio"),
        )


def run_trace(
    rom: str | Path,
    frames: int,
    *,
    core: LibretroCore | None = None,
    inputs: dict[int, dict[tuple[int, int, int, int], int]] | None = None,
    evidence_dir: str | Path | None = None,
    video_path: str | Path | None = None,
    fps: float = 59.92,
    breakpoints: list[int] | None = None,
    watchpoints: list[int] | None = None,
    audio_path: str | Path | None = None,
    state_in: str | Path | None = None,
    state_out: str | Path | None = None,
    probes=None,
    region: str | None = None,
) -> RunTrace:
    """Run one ROM and produce a golden trace plus optional evidence artifacts.

    `audio_path` writes the run's audio as a WAV at the core's sample rate.
    `state_in` loads a savestate before the first frame; `state_out` saves
    one after the last frame. `probes(core, rom_size)` returns more hook
    consumers (tools.emulator.probes) for this run. `region` (one of
    `REGIONS`) sets the console region of a core made here.
    """
    rom_path = Path(rom)
    owned = core is None
    if region not in (None, "auto") and not owned:
        raise LibretroError("region applies only to a core made by run_trace")
    instance = core or LibretroCore(options=region_options(region))
    try:
        if owned:
            instance.load_game(rom_path)
        if state_in:
            instance.load_state(Path(state_in).read_bytes())
        rom_bytes = rom_path.read_bytes()
        session = DebugSession(instance, len(rom_bytes))
        for pc in breakpoints or []:
            session.add_breakpoint(pc)
        for address in watchpoints or []:
            session.add_watchpoint(address)
        if probes is not None:
            session.observers.extend(probes(instance, len(rom_bytes)))

        capture: VideoCapture | None = None
        if video_path:
            capture = VideoCapture(Path(video_path).parent / "frames", "frame")

        def sink(frame: int, width: int, height: int, rgb: bytes) -> None:
            if capture is not None:
                capture(frame, width, height, rgb)

        # One run driven frame by frame so breakpoints and hooks are observed.
        audio = None
        if audio_path:
            from .audio_dump import AudioCapture
            audio = AudioCapture.for_core(audio_path, instance)
        session_result = session.run(
            frames, inputs=inputs, stop_on_hit=False, frame_sink=sink,
            audio_sink=audio,
        )
        if audio is not None:
            audio.write()
        if state_out:
            Path(state_out).write_bytes(instance.save_state())
        audio_digest = instance._audio_digest
        digests = session_result["digests"]

        evidence: dict[str, str] = {}
        if evidence_dir:
            evidence = session.write_evidence(evidence_dir)

        video: str | None = None
        if capture is not None and capture.count:
            video = str(encode(capture, video_path, fps=fps))

        cdl_bytes = session.recorder.map.to_bytes()
        return RunTrace(
            rom=rom_path.name,
            rom_sha1=sha1(rom_bytes),
            frames=session.frame_count,
            digests=digests,
            audio_digest=audio_digest,
            ram_sha1=session.ram_hash(),
            cdl_sha1=sha1(cdl_bytes),
            cdl_report=session.cdl_report().to_dict(),
            video=video,
            evidence=evidence,
            audio=str(audio_path) if audio is not None else None,
        )
    finally:
        if owned:
            instance.close()


def save_trace(trace: RunTrace, path: str | Path) -> None:
    Path(path).write_text(
        json.dumps(trace.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def load_trace(path: str | Path) -> RunTrace:
    return RunTrace.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


def compare_traces(actual: RunTrace, expected: RunTrace) -> dict[str, Any]:
    """Compare two runs field by field, reporting the first divergence."""
    checks: dict[str, bool] = {
        "rom_sha1": actual.rom_sha1 == expected.rom_sha1,
        "frames": actual.frames == expected.frames,
        "digests": actual.digests == expected.digests,
        "audio_digest": actual.audio_digest == expected.audio_digest,
        "ram_sha1": actual.ram_sha1 == expected.ram_sha1,
        "cdl_sha1": actual.cdl_sha1 == expected.cdl_sha1,
    }
    first_frame: int | None = None
    limit = min(len(actual.digests), len(expected.digests))
    for index in range(limit):
        if actual.digests[index] != expected.digests[index]:
            first_frame = index
            break
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "first_divergent_frame": first_frame,
    }


def smoke_one(rom: str | Path, frames: int = 3) -> dict[str, Any]:
    """Load and run exactly one cartridge; used by the isolated worker."""
    rom_path = Path(rom)
    try:
        with LibretroCore() as core:
            core.load_game(rom_path)
            geometry = core.geometry
            outcome = core.run(frames)
            return {
                "rom": rom_path.name,
                "sha1": sha1(rom_path.read_bytes()),
                "loaded": True,
                "width": geometry.width,
                "height": geometry.height,
                "fps": round(geometry.fps, 3),
                "frames": outcome["frames"],
                "digests": outcome["digests"],
            }
    except (LibretroError, OSError, ValueError) as exc:
        return {
            "rom": rom_path.name,
            "sha1": sha1(rom_path.read_bytes()) if rom_path.exists() else "",
            "loaded": False,
            "error": str(exc),
        }


def library_smoke(directory: str | Path, frames: int = 3,
                  limit: int | None = None, isolate: bool = True) -> dict[str, Any]:
    """Load and run every cartridge in the library.

    With ``isolate`` the work runs in one subprocess per ROM, so a native crash
    in a single unusual image cannot take down the whole CI job. Without it the
    run is faster but a crash is fatal.
    """
    import subprocess

    roms = list_roms(directory)
    if limit is not None:
        roms = roms[:limit]
    results: list[dict[str, Any]] = []
    for rom in roms:
        if not isolate:
            results.append(smoke_one(rom, frames))
            continue
        try:
            completed = subprocess.run(
                [sys.executable, "-m", "tools.emulator.cli", "worker", str(rom),
                 "--frames", str(frames)],
                capture_output=True, text=True, timeout=120,
            )
            if completed.returncode == 0:
                results.append(json.loads(completed.stdout))
            else:
                results.append({
                    "rom": rom.name,
                    "sha1": sha1(rom.read_bytes()) if rom.exists() else "",
                    "loaded": False,
                    "error": (completed.stderr or "worker exited with "
                              f"code {completed.returncode}").strip()[:300],
                })
        except subprocess.TimeoutExpired:
            results.append({
                "rom": rom.name, "sha1": sha1(rom.read_bytes()),
                "loaded": False, "error": "worker timed out",
            })
    passed = sum(1 for item in results if item["loaded"])
    return {
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "frames": frames,
        "isolated": isolate,
        "roms": results,
    }


def write_report(path: str | Path, data: dict[str, Any]) -> None:
    Path(path).write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
