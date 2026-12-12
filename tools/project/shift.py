"""The shift test: a disassembly with no fixed address survives being moved.

`shifted_image` copies the source tree to ``build/shift/``, inserts N filler
bytes (``dcb.b``) just before the line of ``main.asm`` that starts each chosen
region, and assembles it (data and asset files give their dump bytes). Every label
moves; a reference written as a number does not.

`compare_runs` replays the same scenario inputs on two images in the
emulator and reports, per scenario, the first frame whose picture differs
and the first frame whose audio differs. Identical runs mean the moved image
behaves as the dump: nothing it reads or jumps to was left at a fixed
address. A difference points at the first frame where something was.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from tools.assembler import AssemblerError
from tools.common.rom import repair_checksum

from .build import assemble_tree, dump_sources, project_layout, rebuild
from .errors import ProjectError
from .project import regions_of
from .symbols import expand_units


@dataclass
class Difference:
    scenario: str
    frame: int
    kind: str           # "video" or "audio"


ENDS_FLOW = ("RTS", "RTE", "RTR", "BRA", "JMP")


def falls_through(data: bytes, start: int, end: int) -> bool:
    """Whether the code in start..end can run on into the next byte: its last
    instruction is not a return, an unconditional branch or a jump."""
    from tools.disassembler.api import decode

    at, last = start, None
    while at < end:
        record = decode(data[at:end], address=at, count=1).records[0]
        if record.length <= 0:
            return True
        last, at = record, at + record.length
    return last is None or not last.mnemonic.upper().split(".")[0] in ENDS_FLOW


def _region_line(lines: list[str], start: int, names: dict[int, str], units: dict) -> int:
    unit = units.get(start)
    if unit is not None and unit.get("unit", "main.asm") != "main.asm":
        wanted = f'include "{unit["unit"]}"'
        for index, line in enumerate(lines):
            if line.split(";", 1)[0].strip().replace("\t", " ").endswith(wanted):
                return index
    name = names.get(start)
    if name:
        for index, line in enumerate(lines):
            if line.startswith(f"{name}:"):
                return index
    raise ProjectError(f"no line of main.asm starts the region at {start:06X}")


def shifted_image(project, rom: bytes, points: list[tuple[int, int]]) -> bytes:
    """The image assembled with `count` filler bytes before each region `start`."""
    regions = {g["start"]: g for g in regions_of(project.read_map(rom))}
    for start, count in points:
        if count <= 0 or count % 2:
            raise ProjectError(f"shift {start:06X}: the count must be even and positive, "
                               f"not {count}")
        region = regions.get(start)
        if region is None:
            raise ProjectError(f"shift: {start:06X} is not the start of a map region")
        if region["class"] in ("vectors", "header"):
            raise ProjectError(f"shift: {start:06X} is the {region['class']}; shift after it")
        before = next((g for g in regions.values() if g["end"] == start), None)
        if before is not None and before["class"] == "code" and falls_through(
                rom, before["start"], start):
            raise ProjectError(f"shift: the code before {start:06X} falls through into it; "
                               f"filler there would run: choose another point")
    main = project.build_path("main")
    work = project.build_path("output").parent / "shift"
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(main.parent, work)
    target = work / main.name
    lines = target.read_text(encoding="utf-8").split("\n")
    tree, names = project_layout(project, rom)
    units = expand_units(project.read_symbols())
    for start, count in sorted(points, reverse=True):
        at = _region_line(lines, start, names, units)
        while at and lines[at - 1].split(";", 1)[0].split()[:1] == ["align"]:
            at -= 1                     # before the region's alignment, which absorbs it
        lines.insert(at, f"\t\tdcb.b\t${count:X},$00\t; shift test")
    text = dump_sources("\n".join(lines), project, rom, tree, names)
    target.write_text(text, encoding="utf-8")
    files, _ = rebuild(project, rom, tree, names, text, use_dump=True)
    try:
        image, _ = assemble_tree(target, rom, files or None)
    except AssemblerError as exc:
        raise ProjectError(f"the shifted copy does not assemble: {exc}") from exc
    return image


def reference_image(rom: bytes, size: int) -> bytes:
    """The dump grown to `size` with zero bytes at its end, as the shifted image
    is: the header's ROM end (when it named the dump's last byte) and the
    checksum follow. A boot checksum loop then takes as long on both, so the
    two runs keep the same timing."""
    if size <= len(rom):
        return rom
    out = bytearray(rom + bytes(size - len(rom)))
    if int.from_bytes(rom[0x1A4:0x1A8], "big") == len(rom) - 1:
        out[0x1A4:0x1A8] = (size - 1).to_bytes(4, "big")
    return repair_checksum(bytes(out))


def _replay(rom_path: Path, inputs: Path, frames: int) -> tuple[list[bytes], list[int]]:
    from tools.emulator.input_replay import InputRecorder
    from tools.emulator.libretro import LibretroCore, region_options

    events = InputRecorder.load(inputs)
    video: list[bytes] = []

    def sink(frame: int, width: int, height: int, rows: bytes) -> None:
        video.append(hashlib.sha1(width.to_bytes(2, "big") + height.to_bytes(2, "big")
                                  + rows).digest())

    core = LibretroCore(options=region_options(InputRecorder.region(inputs)))
    try:
        core.load_game(rom_path)
        result = core.run(frames, inputs=InputRecorder.to_inputs(events, frames),
                          raw_frame_sink=sink)
    finally:
        core.close()
    return video, list(result["digests"])


def emulator_runner(rom: bytes, inputs: Path, frames: int) -> tuple[list[bytes], list[int]]:
    """Per-frame picture hashes and per-frame audio digests of one replay.

    Each replay runs in a fresh Python process: the core keeps state across
    instances in one process, and loading with a region option after an
    earlier instance crashes it."""
    with tempfile.TemporaryDirectory() as scratch:
        path, out = Path(scratch) / "image.bin", Path(scratch) / "run.json"
        path.write_bytes(rom)
        root = Path(__file__).resolve().parents[2]
        done = subprocess.run([sys.executable, "-m", "tools.project.shift", str(path),
                               str(Path(inputs).resolve()), str(frames), str(out)],
                              cwd=root, capture_output=True, text=True)
        if done.returncode != 0:
            raise ProjectError(f"emulator run failed: {done.stderr.strip()[-400:]}")
        result = json.loads(out.read_text(encoding="utf-8"))
    return [bytes.fromhex(h) for h in result["video"]], result["audio"]


def scenario_runs(project, only: list[str] | None = None,
                  frames: int | None = None) -> list[tuple[str, Path, int]]:
    """(name, input file, frames) of the declared scenarios; inputs must be current."""
    from .evidence import _folder, _select, scenarios, write_inputs

    _, runs = scenarios(project)
    runs = _select(runs, only)
    stale = write_inputs(project, check=True, only=[run["name"] for run in runs]).stale
    if stale:
        raise ProjectError(f"input files out of date: {', '.join(stale)}; run the inputs command")
    folder = _folder(project, "inputs")
    return [(run["name"], folder / f"{run['name']}.json",
             min(run["frames"], frames) if frames else run["frames"]) for run in runs]


def compare_runs(rom_a: bytes, rom_b: bytes, runs: list[tuple[str, Path, int]],
                 runner=None) -> list[Difference]:
    """The first differing frame of each scenario, for the picture and the audio."""
    runner = runner or emulator_runner
    found = []
    for scenario, inputs, frames in runs:
        video_a, audio_a = runner(rom_a, inputs, frames)
        video_b, audio_b = runner(rom_b, inputs, frames)
        for kind, first, second in (("video", video_a, video_b), ("audio", audio_a, audio_b)):
            for frame, (x, y) in enumerate(zip(first, second)):
                if x != y:
                    found.append(Difference(scenario, frame, kind))
                    break
            else:
                if len(first) != len(second):
                    found.append(Difference(scenario, min(len(first), len(second)), kind))
    return found


if __name__ == "__main__":       # one replay in its own process (see emulator_runner)
    _video, _audio = _replay(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
    Path(sys.argv[4]).write_text(json.dumps({"video": [h.hex() for h in _video],
                                             "audio": _audio}), encoding="utf-8")
