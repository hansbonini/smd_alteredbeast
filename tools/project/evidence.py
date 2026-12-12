"""CDL evidence from the scenarios declared in project.yaml.

project.yaml::

    evidence:  {cdl: evidence/cdl, inputs: evidence/inputs}
    scenarios:
      pad: megadrive
      hold: 4
      patterns: {name: {step: 24, rules: [...]}}
      runs:
      - {name: attract, frames: 12000, inputs: []}
      - {name: attract_jp, frames: 12000, region: ntsc-j, inputs: []}

`write_inputs` renders every run to ``<inputs>/<name>.json``
(`segacode-inputs/1`, see `tools.emulator.scenarios`); `record` replays each
one in the emulator and stores its code/data log as ``<cdl>/<name>.cdl``,
which recon reads.
"""

from __future__ import annotations

import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from tools.emulator.scenarios import ScenarioError, render

from .errors import ProjectError


@dataclass
class InputsResult:
    written: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    stale: list[str] = field(default_factory=list)


def scenarios(project) -> tuple[dict, list[dict]]:
    """The shared settings and the runs declared in project.yaml."""
    config = project.config.get("scenarios")
    if not config:
        raise ProjectError(f"{project.file.name} declares no scenarios")
    shared = ("pad", "hold", "patterns", "region")
    defaults = {key: config[key] for key in shared if key in config}
    unknown = set(config) - {*shared, "runs"}
    if unknown:
        raise ProjectError(f"scenarios: unknown keys {', '.join(sorted(unknown))}")
    runs = config.get("runs", [])
    names = [run.get("name") for run in runs]
    for name in names:
        if not name or not isinstance(name, str) or "/" in name or "\\" in name:
            raise ProjectError(f"scenarios: bad run name {name!r}")
    if len(set(names)) != len(names):
        raise ProjectError("scenarios: run names must be unique")
    return defaults, runs


def _folder(project, key: str) -> Path:
    relative = project.config.get("evidence", {}).get(key)
    if not relative:
        raise ProjectError(f"{project.file.name} names no evidence.{key} folder")
    return project.path(relative)


def _select(runs: list[dict], only: list[str] | None) -> list[dict]:
    if not only:
        return runs
    known = {run["name"] for run in runs}
    missing = [name for name in only if name not in known]
    if missing:
        raise ProjectError(f"unknown scenario {', '.join(missing)}; known: {', '.join(sorted(known))}")
    return [run for run in runs if run["name"] in only]


def _render(run: dict, defaults: dict) -> str:
    try:
        return render(run, defaults)
    except ScenarioError as exc:
        raise ProjectError(str(exc)) from exc


def write_inputs(project, *, check: bool = False, only: list[str] | None = None) -> InputsResult:
    """Render every scenario to its input file. An existing file keeps its line
    endings; with `check`, nothing is written and differing files are stale."""
    defaults, runs = scenarios(project)
    folder = _folder(project, "inputs")
    result = InputsResult()
    for run in _select(runs, only):
        text = _render(run, defaults)
        path = folder / f"{run['name']}.json"
        current = path.read_bytes() if path.is_file() else None
        eol = b"\r\n" if current and b"\r\n" in current else b"\n"
        if current is not None and current.replace(b"\r\n", b"\n") == text.encode("utf-8"):
            result.unchanged.append(run["name"])
        elif check:
            result.stale.append(run["name"])
        else:
            folder.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8").replace(b"\n", eol))
            result.written.append(run["name"])
    return result


def record(project, rom_path, *, only: list[str] | None = None, log=print) -> list[dict]:
    """Replay each scenario's input file on the ROM and store its CDL map.

    The input files must be up to date (run `write_inputs` first); the ROM
    must already be the pinned dump (`Project.load_rom`)."""
    from tools.emulator.input_replay import InputRecorder
    from tools.emulator.verify import run_trace

    defaults, runs = scenarios(project)
    runs = _select(runs, only)
    stale = write_inputs(project, check=True, only=[run["name"] for run in runs]).stale
    if stale:
        raise ProjectError(f"input files out of date: {', '.join(stale)}; run the inputs command")
    inputs_dir, cdl_dir = _folder(project, "inputs"), _folder(project, "cdl")
    cdl_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for run in runs:
        file = inputs_dir / f"{run['name']}.json"
        events = InputRecorder.load(file)
        frames = run["frames"]
        with tempfile.TemporaryDirectory() as scratch:
            trace = run_trace(rom_path, frames,
                              inputs=InputRecorder.to_inputs(events, frames),
                              evidence_dir=scratch, region=InputRecorder.region(file))
            target = cdl_dir / f"{run['name']}.cdl"
            shutil.copyfile(Path(scratch) / "run.cdl", target)
        report = trace.cdl_report
        results.append({"name": run["name"], "frames": trace.frames, "cdl": str(target),
                        "cdl_sha1": trace.cdl_sha1, "code": report.get("rom_executed"),
                        "data": report.get("rom_data")})
        log(f"{run['name']}: {trace.frames} frames, {report.get('rom_executed')} code bytes, "
            f"{report.get('rom_data')} data bytes -> {target}")
    return results
