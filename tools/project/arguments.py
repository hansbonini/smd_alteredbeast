"""Register arguments at every call to a routine (`cli args`).

The code regions of the map are decoded in order and indexed
(`tools.disassembler.values.CodeIndex`); each call (or branch) to the
routine is walked back to the instructions that set the registers. A
constant, a table entry (`L[$TABLE+D1.W]`) or a word-offset table
(`$BASE+W[$BASE+D0.W]`) found this way is evidence for a new fact; it is
never turned into one by itself.

Entries that the records do not show - the 68000 vectors, jump-table
targets, routines that are never called, code whose address is taken and
the targets of indirect facts - add an unknown term instead of a guess.
"""

from __future__ import annotations

import re

from tools.disassembler.api import decode
from tools.disassembler.sweep import m68k_vector_entries
from tools.disassembler.values import REGISTERS, CodeIndex, call_arguments

from .errors import ProjectError
from .facts import indirect_targets, prove
from .project import regions_of
from .recon import references
from .symbols import names_of

_HEX = re.compile(r"^(?:\$|0x)?([0-9A-Fa-f]+)$")


def code_index(project, data: bytes) -> CodeIndex:
    stored = project.read_map(data)
    records = []
    for g in regions_of(stored):
        if g["class"] == "code":
            records += decode(data[g["start"]:g["end"]], address=g["start"], strict=True,
                              count=(g["end"] - g["start"]) // 2 + 1).records
    starts = {r.address for r in records}
    _, call_targets, data_refs = references(records, len(data))
    functions = {int(a, 16) for a, kind in stored["labels"].items() if kind == "sub"}
    entries = set(m68k_vector_entries(data)) | (functions - call_targets)
    entries |= set(data_refs) & starts
    entries |= {t for item in prove(data, project.facts).indirect for t in indirect_targets(item)}
    return CodeIndex(records, data, entries & starts)


def routine_address(project, data: bytes, routine: str) -> tuple[int, str | None]:
    """A routine given by name or by address ($8192, 0x8192, 8192)."""
    names = names_of(project, data)
    for at, name in names.items():
        if name == routine:
            return at, name
    match = _HEX.match(routine)
    if not match:
        raise ProjectError(f"no label named {routine!r}")
    at = int(match.group(1), 16)
    return at, names.get(at)


def registers_of(requested: list[str] | None, allowed=REGISTERS) -> list[str]:
    out = []
    for item in requested or ["A0"]:
        for reg in item.upper().replace(",", " ").split():
            reg = "A7" if reg == "SP" else reg
            if reg not in allowed:
                raise ProjectError(f"not a tracked register: {reg} "
                                   f"({allowed[0]}-{allowed[7]}, {allowed[8]}-{allowed[-1]})")
            if reg not in out:
                out.append(reg)
    return out


def routine_arguments(project, data: bytes, routine: str, registers: list[str] | None = None,
                      call_depth: int = 2) -> dict:
    at, name = routine_address(project, data, routine)
    index = code_index(project, data)
    if at not in index.by_start:
        raise ProjectError(f"{routine}: ${at:06X} is not an instruction of the map")
    regs = registers_of(registers)
    sites = call_arguments(index, at, regs, call_depth=call_depth)
    names = names_of(project, data)
    routines = sorted(a for a, kind in project.read_map(data)["labels"].items() if kind == "sub")
    return {"routine": at, "name": name, "registers": regs,
            "entry": at in index.entries,
            "sites": [{**s, "caller": _owner(names, routines, s["at"])} for s in sites]}


def _owner(names: dict[int, str], routines: list[str], at: int) -> str | None:
    """The routine whose entry is the nearest one at or before `at`."""
    starts = [int(a, 16) for a in routines]
    best = max((a for a in starts if a <= at), default=None)
    return None if best is None else names.get(best, f"${best:06X}")


def summary(result: dict) -> str:
    title = result["name"] or f"${result['routine']:06X}"
    lines = [f"{title} (${result['routine']:06X}): {len(result['sites'])} call sites"
             + ("; also entered through a table, vector or pointer" if result["entry"] else "")]
    for site in result["sites"]:
        where = f"  ${site['at']:06X}" + (f" in {site['caller']}" if site["caller"] else "")
        lines.append(f"{where}: {site['instruction']}")
        for reg, terms in site["values"].items():
            lines.append(f"    {reg} = " + " | ".join(t.text() for t in terms))
    return "\n".join(lines)


def as_json(result: dict) -> dict:
    return {**result, "sites": [{**s, "values": {r: [t.as_dict() for t in terms]
                                                for r, terms in s["values"].items()}}
                                for s in result["sites"]]}
