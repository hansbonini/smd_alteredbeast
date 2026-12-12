"""Candidate streams (`cli scan`): suggestions for new facts, never regions.

Every candidate is an address in an untyped `data` region that decodes as a
strict stream of a codec. Candidates come from:

* ``argument``  a constant that a decoder of the codec receives (static,
  `tools.disassembler.values` at every call to the decoder);
* ``read``      the start of a span a decoder of the codec reads in a probe
  run (`cli probe --reads`, logs in ``probes/``);
* ``code``      an absolute address in an instruction;
* ``pointer``   a long inside a data or table region;
* ``verified``  the source of a decoder call that `cli probe --verify` found
  to match the codec (logs in ``probes/``): the strongest evidence.

A routine is a *decoder* of a codec when it receives the start of a proven
stream of that codec in a register, reads memory through that register in
its own body, and every other ROM constant it gets in that register is a
proven stream or decodes too (a routine called after the decoder may still
hold the pointer); when it reads a proven stream in a probe
run; or when ``--decoder ROUTINE=CODEC[:REG]`` says so (default A0). Only
constants in the decoder's register are its arguments.

The decoded stream must stay inside its run of data regions. It *ends at a
boundary* when the next byte (after at most 15 bytes of 00 or FF padding) is
the start of a region, a referenced address or another candidate.

Tiers, best first: ``consumed`` (verified, or argument or read of a decoder
of the codec),
``bounded`` (code or pointer, and ends at a boundary), ``loose`` (the rest:
shown with ``--all``). Two streams never overlap: a candidate that overlaps
one of a better tier of the same codec is dropped, and of two candidates of
the same tier the one that starts inside the other (an LZ stream read from
its middle often decodes to its end).
"""

from __future__ import annotations

import bisect
import json
from dataclasses import dataclass, field
from pathlib import Path

from tools.codecs import CodecError, CodecNotFound
from tools.codecs import decode as codec_decode
from tools.codecs import get as codec_get
from tools.disassembler.values import REGISTERS, call_arguments, split_operands

from .arguments import code_index, routine_address
from .errors import ProjectError
from .facts import instruction_text, prove, stream_specs
from .probe import Namer, probe_folder
from .recon import references

TIERS = ("consumed", "bounded", "loose")
MIN_OUTPUT = 32
PADDING = 15


@dataclass
class Candidate:
    start: int
    codec: str
    end: int
    decoded: int
    sources: dict = field(default_factory=dict)     # kind -> sorted evidence
    boundary: int | None = None
    tier: str = "loose"

    def as_dict(self) -> dict:
        return {"start": f"0x{self.start:06X}", "end": f"0x{self.end:06X}",
                "codec": self.codec, "decoded_size": self.decoded, "tier": self.tier,
                "boundary": None if self.boundary is None else f"0x{self.boundary:06X}",
                "sources": self.sources}


def _codecs(project, requested) -> list[str]:
    if requested:
        names = requested
    else:
        names = sorted({item["codec"] for item in project.facts if item["kind"] == "stream"}
                       | {spec["codec"] for item in project.facts if item["kind"] == "table"
                          for spec in stream_specs(item).values()})
    out = []
    for name in names:
        try:
            codec = codec_get(name)
        except CodecNotFound as exc:
            raise ProjectError(f"unknown codec {name!r}") from exc
        if not codec.bounded:
            raise ProjectError(f"{name} has no end marker or size: it cannot be measured")
        out.append(codec.name)
    if not out:
        raise ProjectError("no codec to try: the project has no stream facts; give --codec")
    return out


def _verified(project) -> list[tuple[int, str, int, str]]:
    """(source, codec, routine, note) of every matching call in the verify logs."""
    out = []
    folder = probe_folder(project)
    for path in sorted(folder.glob("*.verify.json")) if folder.is_dir() else ():
        for routine, check in json.loads(path.read_text(encoding="utf-8"))["routines"].items():
            for call in check["calls"]:
                if call["verdict"] == "match":
                    out.append((int(call["source"], 16) & 0xFFFFFF, check["codec"],
                                int(routine, 16), f"{path.name.split('.')[0]}: return "
                                f"{call['return']}, {call['read']} bytes read"))
    return out


def _reads_through(index, entry: int, register: str) -> bool:
    """Some instruction of the routine's own body reads memory through
    `register` in its source operand: (An), (An)+, d(An), d(An,Xn)."""
    body, _ = index._body(entry)
    for record in body:
        operands = split_operands(record.operands.upper())
        source = operands[0] if operands else ""
        if record.mnemonic.upper().startswith(("LEA", "PEA", "MOVEM")):
            continue
        if f"({register})" in source or f"({register},"  in source or f"({register})+" in source:
            return True
    return False


def _probe_runs(project) -> list[tuple[int, int, int]]:
    """(reader PC, start, end) of every run in the probe read logs."""
    runs = []
    folder = probe_folder(project)
    for path in sorted(folder.glob("*.romreads.json")) if folder.is_dir() else ():
        for reader in json.loads(path.read_text(encoding="utf-8"))["readers"]:
            pc = int(reader["pc"], 16)
            runs += [(pc, int(a, 16), int(b, 16)) for a, b, _ in reader["runs"]]
    return runs


def _routine_spans(runs, routine_of) -> list[tuple[int, int, int]]:
    """(routine, start, end): the runs of each routine's instructions joined.
    Joining per routine keeps a stream that one routine reads apart from an
    adjacent one that another routine reads."""
    by_routine: dict[int, list] = {}
    for pc, start, end in runs:
        routine = routine_of(pc)
        if routine is not None:
            by_routine.setdefault(routine, []).append((start, end))
    out = []
    for routine, pieces in by_routine.items():
        merged: list[list[int]] = []
        for start, end in sorted(pieces):
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        out += [(routine, a, b) for a, b in merged]
    return out


def scan(project, data: bytes, *, codecs=None, decoders=(), min_output: int = MIN_OUTPUT,
         include_loose: bool = False) -> dict:
    codecs = _codecs(project, codecs)
    namer = Namer(project, data)
    regions, starts = namer.regions, [g["start"] for g in namer.regions]
    index = code_index(project, data)
    proven = prove(data, project.facts)
    _, _, code_refs = references(index.records, len(data))

    def region_at(at):
        return regions[bisect.bisect_right(starts, at) - 1]

    def in_data(at):
        return 0 <= at < len(data) and region_at(at)["class"] == "data"

    def routine_of(pc):
        best = None
        for start in namer.routines:
            if start > pc:
                break
            best = start
        return best

    # Decoders: {codec: {routine: (why, register or None)}} -------------------
    by_codec: dict[str, dict[int, tuple[str, str | None]]] = {c: {} for c in codecs}
    for item in decoders:
        name, _, rest = item.partition("=")
        codec, _, reg = rest.partition(":")
        reg = (reg or "A0").upper()
        if codec not in by_codec or reg not in REGISTERS:
            raise ProjectError(f"--decoder {item}: give ROUTINE=CODEC[:REG] with a scanned "
                               f"codec and a register D0-D7/A0-A6")
        by_codec[codec][routine_address(project, data, name)[0]] = ("declared", reg)
    stream_codec = {s.start: s.codec for s in proven.streams.values() if s.codec in by_codec}

    def decodes_as(codec, at):
        try:
            codec_decode(codec, data[at:], return_consumed=True)
        except CodecError:
            return False
        return True

    arguments: dict[int, list] = {}
    for target in sorted(index.callers):
        sites = call_arguments(index, target, REGISTERS[8:])
        arguments[target] = sites
        for reg in REGISTERS[8:]:
            constants = {t.value for site in sites for t in site["values"][reg]
                         if t.kind == "const" and 0x200 <= t.value < len(data)}
            for value in sorted(constants & set(stream_codec)):
                codec = stream_codec[value]
                if target in by_codec[codec]:
                    continue
                if _reads_through(index, target, reg) and all(
                        v in stream_codec and stream_codec[v] == codec or decodes_as(codec, v)
                        for v in constants):
                    site = next(s["at"] for s in sites
                                if any(t.kind == "const" and t.value == value
                                       for t in s["values"][reg]))
                    by_codec[codec][target] = (f"receives the proven stream ${value:06X} in "
                                               f"{reg} at ${site:06X}", reg)
    verified = [v for v in _verified(project) if v[1] in by_codec]
    for _, codec, routine, _ in verified:
        by_codec[codec].setdefault(routine, ("matches the codec in probe --verify", None))
    spans = _routine_spans(_probe_runs(project), routine_of)
    for routine, start, end in spans:
        if start in stream_codec:
            by_codec[stream_codec[start]].setdefault(
                routine, (f"reads the proven stream ${start:06X} in a probe run", None))

    # Candidates -------------------------------------------------------------
    found: dict[int, dict[str, set]] = {}

    def add(at, kind, note):
        if in_data(at):
            found.setdefault(at, {}).setdefault(kind, set()).add(note)

    consumed: dict[str, set[int]] = {c: set() for c in codecs}
    for codec, routines in by_codec.items():
        for routine, (_, register) in routines.items():
            for site in arguments.get(routine, ()) if register else ():
                for reg, terms in site["values"].items():
                    if reg != register:
                        continue
                    for t in terms:
                        if t.kind == "const" and in_data(t.value):
                            add(t.value, "argument",
                                f"{reg} at ${site['at']:06X} to {namer.routine(routine)}")
                            consumed[codec].add(t.value)
        for routine, start, end in spans:
            if routine in routines and in_data(start):
                add(start, "read", f"${start:06X}-${end:06X} read by {namer.routine(routine)}")
                consumed[codec].add(start)
    for source, codec, routine, note in verified:
        add(source, "verified", f"{namer.routine(routine)} ({note})")
        if in_data(source):
            consumed[codec].add(source)
    for at, sources in sorted(code_refs.items()):
        for source in sorted(sources):
            add(at, "code", f"${source:06X}: {instruction_text(data, source)}")
    tables = {t.start for t in proven.tables}
    for g in regions:
        if g["class"] != "data" and g["start"] not in tables:
            continue
        for at in range(g["start"] + (g["start"] & 1), g["end"] - 3, 2):
            value = int.from_bytes(data[at:at + 4], "big")
            if 0x200 <= value < len(data):
                add(value, "pointer", f"${at:06X} in {g['name']}")

    def window(at):
        i = bisect.bisect_right(starts, at) - 1
        while i + 1 < len(regions) and regions[i + 1]["class"] == "data":
            i += 1
        return regions[i]["end"]

    decoded: list[Candidate] = []
    for codec in codecs:
        for at in sorted(found):
            try:
                output, used = codec_decode(codec, data[at:window(at)], return_consumed=True)
            except CodecError:
                continue
            sources = {kind: sorted(notes) for kind, notes in found[at].items()}
            decoded.append(Candidate(at, codec, at + used, len(output), sources))

    bounds = sorted(set(starts) | set(code_refs) | {c.start for c in decoded} | {len(data)})
    for c in decoded:
        after = bounds[bisect.bisect_left(bounds, c.end)]
        gap = data[c.end:after]
        if after - c.end <= 1 or (len(gap) <= PADDING and len(set(gap)) == 1
                                  and gap[0] in (0, 0xFF)):
            c.boundary = after
        if c.start in consumed[c.codec]:
            c.tier = "consumed"
        elif c.boundary is not None and ({"code", "pointer"} & set(c.sources)):
            c.tier = "bounded"
        if c.decoded < min_output and c.tier != "consumed":
            c.tier = "loose"

    kept = []
    for c in sorted(decoded, key=lambda c: (TIERS.index(c.tier), c.start)):
        if any(k.codec == c.codec and (
                (k.start < c.end and c.start < k.end and TIERS.index(k.tier) < TIERS.index(c.tier))
                or k.start < c.start < k.end) for k in kept):
            continue
        if c.tier != "loose" or include_loose:
            kept.append(c)
    kept.sort(key=lambda c: (c.start, c.codec))
    holders: dict[str, set[int]] = {}
    for c in kept:
        for note in c.sources.get("pointer", ()):
            holders.setdefault(note.split(" in ", 1)[1], set()).add(c.start)
    groups = {name: sorted(targets) for name, targets in holders.items() if len(targets) >= 3}
    return {"codecs": codecs, "pointer_groups": dict(sorted(groups.items())),
            "decoders": {codec: {f"0x{r:06X}": why for r, (why, _) in sorted(routines.items())}
                         for codec, routines in by_codec.items()},
            "candidates": kept, "tried": len(found), "decoded": len(decoded),
            "namer": namer}


def fact_draft(c: Candidate, data: bytes, namer: Namer) -> str:
    """A stream fact to paste into project.yaml after checking it by hand."""
    lines = ["- kind: stream", f"  name: Stream_{c.start:06X}", f"  start: 0x{c.start:06X}",
             f"  codec: {c.codec}", "  class: stream", f"  decoded_size: 0x{c.decoded:X}"]
    code = [n.split(": ", 1) for n in c.sources.get("code", [])]
    if code:
        lines.append("  code:")
        lines += [f"  - {{at: 0x{at[1:]}, is: '{text}'}}" for at, text in code[:4]]
    why = "; ".join(f"{kind}: {', '.join(notes[:3])}" for kind, notes in c.sources.items())
    lines.append(f"  evidence: 'suggested by scan ({c.tier}): {why.replace(chr(39), chr(39) * 2)}'")
    return "\n".join(lines)


def summary(result: dict, data: bytes, drafts: bool = False) -> str:
    namer = result["namer"]
    lines = [f"codecs: {', '.join(result['codecs'])}; {result['tried']} addresses tried, "
             f"{result['decoded']} decode"]
    for codec, routines in result["decoders"].items():
        for routine, why in routines.items():
            lines.append(f"decoder of {codec}: {namer.routine(int(routine, 16))} ({why})")
    for holder, targets in result["pointer_groups"].items():
        lines.append(f"pointer group: {holder} points at {len(targets)} candidates "
                     f"(${targets[0]:06X}..${targets[-1]:06X}): a table fact?")
    counts = {t: sum(1 for c in result["candidates"] if c.tier == t) for t in TIERS}
    lines.append("candidates: " + ", ".join(f"{n} {t}" for t, n in counts.items() if n))
    for c in result["candidates"]:
        ends = f"ends at ${c.boundary:06X}" if c.boundary is not None else "no boundary"
        lines.append(f"  ${c.start:06X}-${c.end:06X} {c.codec} -> {c.decoded} bytes, {c.tier}, "
                     f"{ends}; in {namer.region(c.start)}")
        for kind, notes in c.sources.items():
            more = f" (+{len(notes) - 3})" if len(notes) > 3 else ""
            lines.append(f"      {kind}: {'; '.join(notes[:3])}{more}")
        if drafts and c.tier == "consumed":
            lines += ["      " + line for line in fact_draft(c, data, namer).splitlines()]
    return "\n".join(lines)


def as_json(result: dict) -> dict:
    return {key: value for key, value in result.items() if key != "namer"} | {
        "candidates": [c.as_dict() for c in result["candidates"]]}
