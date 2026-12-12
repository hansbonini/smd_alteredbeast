"""Reconnaissance: the master ROM map from the dump, the CDL evidence and the facts.

1. seed a recursive sweep (strict decoding, jump tables resolved) with the
   68000 vectors, every instruction start the emulator executed (merged CDL
   files) and the targets of the indirect facts;
2. keep one non-overlapping instruction chain (an executed start wins);
3. re-prove every fact (tools.project.facts): their streams and tables are
   kept out of the sweep and become typed regions;
4. cut the remaining bytes into data regions at every address the code
   references, so each referenced address gets a label;
5. validate the partition (100 percent, no gap, no overlap).

The map is the contract with the source tree. Building it again is safe.
project.yaml stores it as segments (tools.project.segments): only what recon
decides. A region's name is written only when it is not the default for its
class (`tools.project.project.region_name`); the code labels are found again
from the bytes of the code regions (`code_labels`); jump tables and indirect
jumps are found again by every recon (the counts are in the stats, the
indirect facts are in the project).
"""

from __future__ import annotations

import re

from tools.common import read_cdl
from tools.common.cdl import CDL_ROM_DATA_READ, CDL_ROM_EXECUTED
from tools.disassembler.api import decode
from tools.disassembler.sweep import m68k_vector_entries, sweep_detailed

from .errors import FactError, MapError
from .facts import (address, entry_targets, indirect_targets, prove, stream_specs,
                    verify_entry, verify_indirect)
from .project import region_name

MAP_FORMAT = "segacode-rommap/2"
ADDRESS = re.compile(r"(?<![#\w])\$([0-9A-F]{8})")
UNCONDITIONAL = {"return", "unconditional_branch", "exception"}
BASE_CLASSES = {"vectors", "header", "code", "jumptable", "data", "padding"}


def merged_cdl(project, size: int) -> tuple[bytearray, list[str]]:
    flags = bytearray(size)
    used = []
    folder = project.cdl_dir
    if folder is None:
        return flags, used
    for path in sorted(folder.glob("*.cdl")):
        rom_flags, _ = read_cdl(path)
        for index, value in enumerate(rom_flags[:size]):
            flags[index] |= value
        used.append(path.name)
    return flags, used


def chain(records, executed):
    """Drop overlapping instructions; an executed start beats a static one."""
    kept, dropped = [], []
    for record in sorted(records, key=lambda r: (r.address, -(r.address in executed))):
        if kept and record.address < kept[-1].address + kept[-1].length:
            previous = kept[-1]
            if record.address in executed and previous.address not in executed:
                kept[-1] = record
                dropped.append(previous.address)
            else:
                dropped.append(record.address)
            continue
        kept.append(record)
    return kept, dropped


def fact_classes(facts: list[dict]) -> set[str]:
    classes = set()
    for item in facts:
        if item["kind"] in ("stream", "table", "block", "tree"):
            classes.add(item["class"])
        if item["kind"] == "table":
            classes.update(spec["class"] for spec in stream_specs(item).values())
            classes.update(spec["class"] for spec in item.get("formats", {}).values())
    return classes


def validate(regions: list[dict], size: int, classes: set[str]) -> None:
    """A closed class set and an exact partition of the image."""
    position = 0
    names = set()
    for g in regions:
        if g["class"] not in classes:
            raise MapError(f"unknown class {g['class']!r} at {g['start']:06X}")
        if g["start"] != position:
            raise MapError(f"map gap or overlap at {position:06X} / {g['start']:06X}")
        if g["end"] <= g["start"]:
            raise MapError(f"empty region at {g['start']:06X}")
        if g.get("name") in names:
            raise MapError(f"duplicate region name {g['name']}")
        names.add(g.get("name"))
        position = g["end"]
    if position != size:
        raise MapError(f"map ends at {position:06X}, image is {size:06X}")


def references(records, size: int) -> tuple[set, set, dict]:
    """Branch targets, call targets and data references ({address: {from}})
    of an instruction chain."""
    branch_targets, call_targets, data_refs = set(), set(), {}
    for r in records:
        if r.target is not None and r.flow == "call":
            call_targets.add(r.target)
        elif r.target is not None:
            branch_targets.add(r.target)
        for match in ADDRESS.finditer(r.operands):
            value = int(match.group(1), 16)
            if 0x200 <= value < size and value != r.target:
                data_refs.setdefault(value, set()).add(r.address)
    return branch_targets, call_targets, data_refs


def label_kinds(records, functions, size: int) -> dict[int, str]:
    """``sub`` for every function, ``loc`` for every other instruction that a
    branch or an absolute address reaches (LEA/PEA of code, tables at code)."""
    starts = {r.address for r in records}
    branch_targets, _, data_refs = references(records, size)
    labels = {a: "sub" for a in sorted(functions)}
    for a in sorted((branch_targets | set(data_refs)) & starts):
        labels.setdefault(a, "loc")
    return dict(sorted(labels.items()))


def code_labels(data: bytes, regions: list[dict], functions) -> dict[int, str]:
    """The labels of the map, found again from the code regions (integer
    start and end): each one is a chain of instructions decoded in order."""
    records = []
    for g in regions:
        if g["class"] == "code":
            chunk = decode(data[g["start"]:g["end"]], address=g["start"], strict=True,
                           count=(g["end"] - g["start"]) // 2 + 1).records
            if sum(r.length for r in chunk) != g["end"] - g["start"]:
                raise MapError(f"code region {g['start']:06X}-{g['end']:06X} does not decode "
                               f"as a chain of instructions")
            records += chunk
    return label_kinds(records, functions, len(data))


def _claim(owned, start, end, what):
    if any(owned[start:end]):
        raise MapError(f"{what} {start:06X}-{end:06X} overlaps another region")
    owned[start:end] = b"\x01" * (end - start)


def build_map(project, data: bytes) -> dict:
    size = len(data)
    cdl, cdl_files = merged_cdl(project, size)
    executed = {i for i, v in enumerate(cdl) if v & CDL_ROM_EXECUTED}
    vectors = m68k_vector_entries(data)
    proven = prove(data, project.facts)
    fact_ranges = proven.ranges()

    seeds = {t for item in proven.indirect for t in indirect_targets(item)}
    seeds |= {target for target, _ in proven.code}
    seeds |= {t for item in proven.entries for t in entry_targets(item)}
    result = sweep_detailed(data, sorted(set(vectors) | executed | seeds),
                            jump_tables=True, zero_run_is_data=False,
                            data_ranges=fact_ranges)
    records, dropped = chain(result.records, executed)
    for item in proven.indirect:
        verify_indirect(data, item, records)
        result.indirect.discard(address(item["jump"]))
    for item in proven.entries:
        verify_entry(data, item, records)
        if "jump" in item:
            result.indirect.discard(address(item["jump"]))
    starts = {r.address for r in records}
    for target, label in proven.code:
        if target not in starts:
            raise FactError(f"{label} points at {target:06X}, which does not start an "
                            f"instruction of the code")

    offset_tables = {t["base"]: {"jump": j, **t} for j, t in result.tables.items()
                     if t["kind"] == "offset"}

    branch_targets, call_targets, data_refs = references(records, size)
    table_targets = {t for table in result.tables.values() for t in table["targets"]}

    functions = set(vectors) | call_targets | table_targets | seeds
    previous_end = {r.address + r.length: r for r in records}
    for r in records:
        before = previous_end.get(r.address)
        if before is None or (before.flow in UNCONDITIONAL and r.address not in branch_targets):
            functions.add(r.address)
    functions &= starts

    # Regions -----------------------------------------------------------
    regions = [
        {"start": 0x000000, "end": 0x000100, "class": "vectors", "name": "Vectors",
         "evidence": "68000 vector table", "tier": "confirmed"},
        {"start": 0x000100, "end": 0x000200, "class": "header", "name": "Header",
         "evidence": "Mega Drive cartridge header; checksum at 0x18E", "tier": "confirmed"},
    ]
    owned = bytearray(size)
    owned[0:0x200] = b"\x01" * 0x200
    run = None
    for r in records:
        if run and r.address == run["end"]:
            run["end"] += r.length
        else:
            if run:
                regions.append(run)
            run = {"start": r.address, "end": r.address + r.length, "class": "code"}
        owned[r.address:r.address + r.length] = b"\x01" * r.length
    if run:
        regions.append(run)
    for base, table in sorted(offset_tables.items()):
        end = base + table["length"]
        if any(owned[base:end]):
            continue
        owned[base:end] = b"\x01" * (end - base)
        regions.append({"start": base, "end": end, "class": "jumptable",
                        "name": f"jtbl_{base:06X}", "jump": table["jump"],
                        "evidence": f"word offset table of the indexed jump at {table['jump']:06X}",
                        "tier": "traced"})
    # Absolute tables (word addresses, the high part known) and long pointer
    # tables: their entries are addresses, written as labels by the generator.
    for jump, table in sorted(result.tables.items()):
        if table["kind"] not in ("absolute", "pointer"):
            continue
        base, end = table["base"], table["base"] + table["length"]
        if any(owned[base:end]) or any(s < end and base < e for s, e in fact_ranges):
            continue
        owned[base:end] = b"\x01" * (end - base)
        what = ("word address" if table["kind"] == "absolute" else "long address")
        region = {"start": base, "end": end, "class": "jumptable",
                  "name": f"jtbl_{base:06X}", "jump": jump, "table": table["kind"],
                  "evidence": f"{what} table of the indexed jump at {jump:06X}",
                  "tier": "traced"}
        if "high" in table:
            region["high"] = table["high"]
        regions.append(region)

    for table in proven.tables:
        fact = table.fact
        if "ends_at_code" in fact:
            code_at = address(fact["ends_at_code"])
            if table.end != code_at or code_at not in starts:
                raise FactError(f"{fact['name']} ends at {table.end:06X}, not at the code "
                                f"at {code_at:06X}")
        _claim(owned, table.start, table.end, fact["name"])
        region = {"start": table.start, "end": table.end, "class": fact["class"],
                  "name": fact["name"], "evidence": fact.get("evidence", ""),
                  "tier": "confirmed"}
        if "format" in fact:
            region["format"] = fact["format"]
        if table.stale:
            region["stale_entries"] = table.stale
            codecs = sorted({spec["codec"] for spec in stream_specs(fact).values()})
            what = [f"{'/'.join(codecs)} streams"] if codecs else []
            what += ["code"] if fact.get("code_fields") else []
            region["evidence"] += (f"; entries {', '.join(map(str, table.stale))} point at "
                                   f"bytes that are not {' or '.join(what)}")
        regions.append(region)
    for block in proven.blocks:
        fact = block.fact
        _claim(owned, block.start, block.end, fact["name"])
        evidence = fact.get("evidence", "")
        if getattr(block, "nodes", None):
            counts = ", ".join(f"{n} at level {i}" for i, n in enumerate(block.nodes))
            evidence = f"{evidence}; nodes: {counts}" if evidence else f"nodes: {counts}"
        regions.append({"start": block.start, "end": block.end, "class": fact["class"],
                        "name": fact["name"], "evidence": evidence,
                        "tier": fact.get("tier", "confirmed"),
                        **({"fill": fact["fill"]} if "fill" in fact else {})})
    for start, stream in sorted(proven.streams.items()):
        _claim(owned, stream.start, stream.end, stream.name)
        read = all(cdl[a] & CDL_ROM_DATA_READ for a in range(stream.start, stream.end))
        parts = [f"{stream.codec} stream, {stream.decoded_size} bytes decoded"]
        if stream.refs:
            parts.append(f"pointed to by {', '.join(stream.refs)}")
        if stream.evidence:
            parts.append(stream.evidence)
        if read:
            parts.append("every byte read in the CDL runs")
        regions.append({"start": stream.start, "end": stream.end, "class": stream.cls,
                        "name": stream.name, "codec": stream.codec,
                        "decoded_size": stream.decoded_size, "evidence": "; ".join(parts),
                        "tier": stream.tier or ("confirmed" if read else "traced")})

    cuts = set(data_refs) | {s for s, _ in fact_ranges}
    index = 0
    while index < size:
        if owned[index]:
            index += 1
            continue
        end = index + 1
        while end < size and not owned[end] and end not in cuts:
            end += 1
        regions.append({"start": index, "end": end, "class": "data"})
        index = end

    regions.sort(key=lambda g: g["start"])
    last = regions[-1]
    if last["class"] == "data":           # trailing fill up to the end of the image
        fill = data[last["end"] - 1]
        start = last["end"]
        while start > last["start"] and data[start - 1] == fill:
            start -= 1
        if last["end"] - start >= 256:
            if start > last["start"]:
                regions.insert(len(regions) - 1,
                               {"start": last["start"], "end": start, "class": "data"})
            regions[-1] = {"start": start, "end": last["end"], "class": "padding",
                           "name": f"padding_{start:06X}", "fill": fill, "evidence": "fill byte up to the end of the image",
                           "tier": "confirmed"}

    for g in regions:
        cls, start, end = g["class"], g["start"], g["end"]
        if cls == "code":
            ran = any(a in executed for a in range(start, end) if a in starts)
            g["name"] = f"code_{start:06X}"
            g["evidence"] = "executed in the CDL runs" if ran else "reached by the static sweep"
            g["tier"] = "confirmed" if ran else "traced"
        elif cls == "data":
            g["name"] = f"data_{start:06X}"
            refs = sorted(data_refs.get(start, ()))
            read = any(cdl[a] & CDL_ROM_DATA_READ for a in range(start, end))
            g["evidence"] = (f"referenced by {', '.join(f'{a:06X}' for a in refs[:4])}"
                             + (" ..." if len(refs) > 4 else "") if refs
                             else "unreferenced bytes between known regions")
            if read:
                g["evidence"] += "; read in the CDL runs"
            g["tier"] = "raw"

    validate(regions, size, BASE_CLASSES | fact_classes(project.facts))
    for g in regions:
        if g.get("name") == region_name(g["class"], g["start"]):
            del g["name"]
        g["start"], g["end"] = f"{g['start']:06X}", f"{g['end']:06X}"
        if "jump" in g:
            g["jump"] = f"{g['jump']:06X}"

    labels = label_kinds(records, functions, size)
    stats = {
        "cdl_files": cdl_files,
        "executed_starts": len(executed),
        "instructions": len(records),
        "code_bytes": sum(r.length for r in records),
        "functions": len(functions),
        "jump_tables": len(result.tables),
        "indirect_unresolved": [f"{a:06X}" for a in sorted(result.indirect)],
        "dropped_overlaps": [f"{a:06X}" for a in dropped],
        "invalid_paths": len(result.invalid),
        "data_refs": len(data_refs),
    }
    return {
        "format": MAP_FORMAT,
        "regions": regions,
        "labels": {f"{a:06X}": kind for a, kind in sorted(labels.items())},
        "stats": stats,
    }
