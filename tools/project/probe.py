"""Emulator probes over the declared scenarios (`cli probe`).

Each scenario of project.yaml is replayed (its input file must be up to
date) with the probes of `tools.emulator.probes`:

* ``--entry ROUTINE`` (a label or an address, repeatable): the 68000
  registers at the first instruction of the routine on every call, and the
  return address at (A7): `<scenario>.entries.json`;
* ``--reads``: every ROM read with the instruction that made it, joined into
  spans of consecutive bytes: `<scenario>.romreads.json`;
* ``--verify ROUTINE=CODEC[:SRC:DST][+OPTION=REG ...]``: each call of a
  decoder routine from entry to return (source register SRC, default A0, in
  the ROM; destination DST, default A1, in work RAM; a codec option taken
  from a register at entry, e.g. ``+base=D0``), and whether the codec
  decodes the source to exactly the bytes the routine wrote while consuming
  exactly the bytes it read (or that rounded up to an even address, for a
  routine that word-aligns its source pointer): `<scenario>.verify.json`. This is the proof that a codec is the
  game's format, and of each stream it decoded;
* ``--dma``: every 68000-to-VDP DMA, rebuilt from the control port writes
  (source, length, target, the PC that started it), joined into spans of ROM
  bytes: `<scenario>.dma.json`. A DMA from the ROM is not a 68000 read.

The logs go to ``probes/`` next to the build output: they are derived from
the dump and the scenarios, and can be made again. The summary names the
routine that holds each reader and call site and the map region each span
starts in; what it shows is evidence for facts, never a fact by itself.
"""

from __future__ import annotations

import json
from pathlib import Path

from tools.emulator.libretro import M68K_REGISTERS
from tools.codecs import CodecError
from tools.codecs import decode as codec_decode
from tools.codecs import get as codec_get
from tools.emulator.probes import CallCapture, EntryLog, RomReadLog, VdpDmaLog

from .arguments import registers_of, routine_address
from .errors import ProjectError
from .evidence import _folder, _select, scenarios, write_inputs
from .project import owner, regions_of
from .symbols import names_of


def probe_folder(project) -> Path:
    return project.build_path("output").parent / "probes"


class Namer:
    """Names of addresses: the routine holding a PC, the region of a byte."""

    def __init__(self, project, data: bytes):
        stored = project.read_map(data)
        self.names = names_of(project, data)
        self.routines = sorted(int(a, 16) for a, kind in stored["labels"].items()
                               if kind == "sub")
        self.regions = regions_of(stored)

    def routine(self, pc: int) -> str:
        """The routine holding `pc` (name+offset), or the bare address when
        `pc` is not in a code region."""
        region = next((g for g in self.regions if g["start"] <= pc < g["end"]), None)
        if region is None or region["class"] != "code":
            return f"${pc:06X}"
        best = None
        for start in self.routines:
            if start > pc:
                break
            best = start
        if best is None:
            return f"${pc:06X}"
        name = self.names.get(best, f"${best:06X}")
        return name if best == pc else f"{name}+${pc - best:X}"

    def region(self, at: int) -> str:
        return owner(self.regions, at)


def _verify_specs(project, data, verify) -> list[tuple[int, str, str, str, dict]]:
    specs = []
    for item in verify:
        name, _, rest = item.partition("=")
        rest, *option_items = rest.split("+")
        options = {}
        for option in option_items:
            key, _, reg = option.partition("=")
            if not key or reg.upper() not in M68K_REGISTERS[:16]:
                raise ProjectError(f"--verify {item}: give an option as +NAME=REG (D0-D7/A0-A7)")
            options[key] = reg.upper()
        codec, *regs = rest.split(":")
        if len(regs) not in (0, 2) or not codec:
            raise ProjectError(f"--verify {item}: give ROUTINE=CODEC or ROUTINE=CODEC:SRC:DST")
        try:
            codec = codec_get(codec).name
        except Exception as exc:
            raise ProjectError(f"--verify {item}: unknown codec {codec!r}") from exc
        source, destination = (r.upper() for r in regs) if regs else ("A0", "A1")
        allowed = M68K_REGISTERS[:16]
        if source not in allowed or destination not in allowed:
            raise ProjectError(f"--verify {item}: registers must be D0-D7/A0-A7")
        specs.append((routine_address(project, data, name)[0], codec, source, destination,
                      options))
    return specs


def check_call(data: bytes, codec: str, call, options: dict | None = None) -> dict:
    """Does the codec reproduce one captured decoder call? `options` maps a
    codec option to the register (captured at entry) that holds its value."""
    out = call.to_dict()
    values = {key: call.extra[reg] for key, reg in (options or {}).items()}
    if values:
        out["options"] = {key: f"0x{value:X}" for key, value in values.items()}
    source = call.source & 0xFFFFFF
    if call.source_end is None:
        out["verdict"] = "unfinished"
        return out
    if source >= len(data):
        out["verdict"] = "source not in the ROM"
        return out
    if call.output is None and call.ram is None:
        out["verdict"] = "destination not in work RAM"
        return out
    read = (call.source_end - call.source) & 0xFFFFFF
    try:
        output, used = codec_decode(codec, data[source:], return_consumed=True, **values)
    except CodecError as exc:
        out.update(verdict="does not decode", error=str(exc))
        return out
    written = call.output
    if written is None:                   # the routine restored its destination register
        at = (call.destination & 0xFFFF)
        written = call.ram[at:at + len(output)]
        out["compared"] = "work RAM at return, decoded length"
    out.update(decoded_size=len(output), consumed=used, read=read)
    aligned = read == used + 1 and (source + read) % 2 == 0
    if output == written and (used == read or aligned):
        out["verdict"] = "match"
        if used != read:
            out["note"] = "source pointer rounded up to a word"
    else:
        first = next((i for i, (a, b) in enumerate(zip(output, written)) if a != b),
                     min(len(output), len(written)))
        out.update(verdict="differs", first_difference=first)
    return out


def run_probes(project, rom_path, data: bytes, *, only=None, entries=(), registers=None,
               reads: bool = False, ignore=(), frames: int | None = None, verify=(),
               dma: bool = False, log=print) -> list[dict]:
    from tools.emulator.input_replay import InputRecorder
    from tools.emulator.verify import run_trace

    if not entries and not reads and not verify and not dma:
        raise ProjectError("nothing to probe: give --entry, --reads, --verify or --dma")
    specs = _verify_specs(project, data, verify)
    if frames is not None and frames < 1:
        raise ProjectError("--frames must be positive")
    targets = [routine_address(project, data, name)[0] for name in entries]
    skipped = [routine_address(project, data, name)[0] for name in ignore]
    regs = registers_of(registers, M68K_REGISTERS[:16])
    defaults, runs = scenarios(project)
    runs = _select(runs, only)
    stale = write_inputs(project, check=True, only=[run["name"] for run in runs]).stale
    if stale:
        raise ProjectError(f"input files out of date: {', '.join(stale)}; run the inputs command")
    inputs_dir, out_dir = _folder(project, "inputs"), probe_folder(project)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for run in runs:
        count = min(run["frames"], frames) if frames else run["frames"]
        file = inputs_dir / f"{run['name']}.json"
        events = InputRecorder.load(file)
        made = {}

        def probes(core, size):
            if targets:
                made["entries"] = EntryLog(core, targets)
            if reads:
                made["romreads"] = RomReadLog(size, ignore=skipped)
            if dma:
                made["dma"] = VdpDmaLog(size)
            for routine, codec, source, destination, options in specs:
                made[f"verify:{routine:06X}"] = (
                    CallCapture(core, [routine], source, destination,
                                extra=sorted(set(options.values()))), codec, options)
            return [p[0] if isinstance(p, tuple) else p for p in made.values()]

        run_trace(rom_path, count, inputs=InputRecorder.to_inputs(events, count), probes=probes,
                  region=InputRecorder.region(file))
        files = {}
        checks = {}
        for kind, probe in made.items():
            if kind.startswith("verify:"):
                capture, codec, options = probe
                checks[capture.routines.copy().pop()] = {
                    "codec": codec, "options": options, "dropped": capture.dropped,
                    "calls": [check_call(data, codec, call, options) for call in capture.calls]}
                continue
            path = out_dir / f"{run['name']}.{kind}.json"
            probe.save(path)
            files[kind] = str(path)
        if checks:
            path = out_dir / f"{run['name']}.verify.json"
            path.write_text(json.dumps({"format": "segacode-verify/1", "routines": {
                f"0x{r:06X}": v for r, v in sorted(checks.items())}}, indent=1) + "\n",
                encoding="utf-8")
            files["verify"] = str(path)
        results.append({"name": run["name"], "frames": count, "files": files,
                        "entries": made.get("entries"), "romreads": made.get("romreads"),
                        "dma": made.get("dma"), "registers": regs, "verify": checks})
        log(f"{run['name']}: {count} frames -> {', '.join(files.values())}")
    return results


def summary(results: list[dict], namer: Namer, shown: int = 16) -> str:
    lines = []
    for result in results:
        lines.append(f"{result['name']} ({result['frames']} frames)")
        entries = result["entries"]
        if entries is not None:
            for address, hits in sorted(entries.entries.items()):
                lines.append(f"  {namer.routine(address)} (${address:06X}): {hits.count} calls")
                for ret, n in sorted(hits.callers.items(), key=lambda item: (-item[1], item[0]))[:shown]:
                    lines.append(f"    from return ${ret:06X} in {namer.routine(ret)}: {n}")
                for reg in result["registers"]:
                    values = hits.values.get(reg, {})
                    text = ", ".join(f"{'other' if v == 'other' else f'${v:08X}'} x{n}"
                                     for v, n in sorted(values.items(), key=_order)[:shown])
                    more = len(values) - shown
                    lines.append(f"    {reg}: {text or '-'}" + (f" (+{more} more)" if more > 0 else ""))
        for routine, check in sorted(result.get("verify", {}).items()):
            calls = check["calls"]
            verdicts = {}
            for c in calls:
                verdicts.setdefault(c["verdict"], []).append(c)
            tally = ", ".join(f"{len(v)} {k}" for k, v in sorted(verdicts.items()))
            lines.append(f"  {namer.routine(routine)} as {check['codec']}: {len(calls)} calls"
                         + (f"; {tally}" if tally else ""))
            seen = set()
            for c in calls:
                key = (c["source"], c["verdict"])
                if key in seen or len(seen) >= shown:
                    continue
                seen.add(key)
                detail = (f"{c['read']} bytes read, {c['decoded_size']} written"
                          if "read" in c else c.get("error", ""))
                lines.append(f"    source ${int(c['source'], 16) & 0xFFFFFF:06X} -> "
                             f"${int(c['destination'], 16) & 0xFFFFFF:06X}: {c['verdict']}"
                             + (f" ({detail})" if detail else ""))
        dma = result.get("dma")
        if dma is not None:
            spans = dma.spans()
            lines.append(f"  DMA: {sum(c for c, _ in dma.transfers.values())} transfers "
                         f"({len(dma.transfers)} kinds), {len(spans)} spans from the ROM")
            for start, end, pcs in sorted(spans, key=lambda s: (s[0] - s[1], s[0]))[:shown]:
                starters = sorted({namer.routine(pc).split("+")[0] for pc in pcs})
                lines.append(f"    ${start:06X}-${end:06X} ({end - start} bytes) sent by "
                             f"{', '.join(starters)}; starts in {namer.region(start)}")
        reads = result["romreads"]
        if reads is not None:
            spans = reads.spans()
            lines.append(f"  ROM reads: {len(reads.reads)} readers, {len(spans)} spans; "
                         f"largest:")
            for start, end, pcs in sorted(spans, key=lambda s: (s[0] - s[1], s[0]))[:shown]:
                readers = sorted({namer.routine(pc).split("+")[0] for pc in pcs})
                lines.append(f"    ${start:06X}-${end:06X} ({end - start} bytes) read by "
                             f"{', '.join(readers)}; starts in {namer.region(start)}")
    return "\n".join(lines)


def _order(item):
    value, count = item
    return (value == "other", -count, 0 if value == "other" else value)
