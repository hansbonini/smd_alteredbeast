"""Proof of the facts written as expressions over labels.

``operand``, ``expr`` and ``align`` facts (tools.project.facts) replace a
number with an expression over the project's names. `prove` only checks
their shape; here each is evaluated with the names in use and compared with
the dump, so the generated source assembles to the same bytes and moves with
its labels.
"""

from __future__ import annotations

import re

from tools.assembler import AssemblerError, assemble
from tools.assembler.assembler import evaluate
from tools.disassembler.api import decode

from .facts import address, prove
from .project import regions_of
from .symbols import names_of

IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
SIZES = {"b": 1, "w": 2, "l": 4, "wle": 2}


def field_bytes(kind: str, value: int) -> bytes:
    size = SIZES[kind]
    value &= (1 << 8 * size) - 1
    return value.to_bytes(size, "little" if kind == "wle" else "big")


def field_source(kind: str, expr: str) -> str:
    """The assembler line of one expression field."""
    if kind == "wle":
        return f"\t\tdc.b\t({expr})&$FF,(({expr})>>8)&$FF"
    return f"\t\tdc.{kind}\t{expr}"


def _symbols(text: str, symbols: dict[str, int]) -> str:
    used = sorted({name for name in IDENTIFIER.findall(text) if name in symbols})
    return "".join(f"{name}\tequ\t${symbols[name]:X}\n" for name in used)


def verify_expressions(project, data: bytes) -> list[str]:
    """Problems with the operand, expr and align facts (empty: all hold)."""
    proven = prove(data, project.facts)
    if not (proven.operands or proven.exprs or proven.aligns):
        return []
    names = names_of(project, data)
    symbols = {name: at for at, name in names.items()}
    regions = {}
    for g in regions_of(project.read_map(data)):
        g["name"] = names.get(g["start"], g["name"])
        regions[g["name"]] = g
    problems = []
    for at, item in sorted(proven.operands.items()):
        record = decode(data[at:at + 10], address=at, count=1).records[0]
        line = f"{record.mnemonic} {item['operands']}"
        try:
            built = assemble(_symbols(line, symbols) + f"    {line}\n", origin=at,
                             preprocess=False).image
        except AssemblerError as exc:
            problems.append(f"operand at {at:06X}: {line} does not assemble: {exc}")
            continue
        if built != data[at:at + record.length]:
            problems.append(f"operand at {at:06X}: {line} assembles to {built.hex()}, the dump "
                            f"holds {data[at:at + record.length].hex()}")
    for item in proven.exprs:
        region = regions.get(item.get("region"))
        if region is None:
            problems.append(f"expr: no map region named {item.get('region')!r}")
            continue
        taken = []
        for field_item in item.get("fields", []):
            at, kind = address(field_item["at"]), field_item.get("type")
            where = f"expr {region['name']} at {at:06X}"
            if kind not in SIZES:
                problems.append(f"{where}: type must be one of {', '.join(SIZES)}")
                continue
            end = at + SIZES[kind]
            if not region["start"] <= at < end <= region["end"]:
                problems.append(f"{where}: the field leaves the region "
                                f"{region['start']:06X}-{region['end']:06X}")
                continue
            if any(a < end and at < b for a, b in taken):
                problems.append(f"{where}: the field overlaps another field")
                continue
            taken.append((at, end))
            try:
                value = evaluate(field_item["expr"], symbols, at)
            except AssemblerError as exc:
                problems.append(f"{where}: {field_item['expr']}: {exc}")
                continue
            if field_bytes(kind, value) != data[at:end]:
                problems.append(f"{where}: {field_item['expr']} = "
                                f"{field_bytes(kind, value).hex()}, the dump holds "
                                f"{data[at:end].hex()}")
    for item in proven.aligns:
        if "absorb" in item:
            filler, region = regions.get(item["absorb"]), regions.get(item.get("region"))
            if (filler is None or region is None or filler["class"] != "padding"
                    or filler["end"] != region["start"] or filler["fill"] != item.get("fill", 0)
                    or not 0 < region["start"] - filler["start"] < item.get("boundary", 0)
                    or filler["start"] % item["boundary"] == 0):
                problems.append(f"align {item.get('region')}: {item['absorb']} is not the padding "
                                f"of that fill that this boundary writes just before it")
        region = regions.get(item.get("region"))
        boundary = item.get("boundary", 0)
        if region is None:
            problems.append(f"align: no map region named {item.get('region')!r}")
        elif not isinstance(boundary, int) or boundary <= 0 or region["start"] % boundary:
            problems.append(f"align {region['name']}: {region['start']:06X} is not on a "
                            f"{boundary:#x} boundary in the dump")
    return problems
