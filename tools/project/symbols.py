"""The project's symbols: names and units.

In memory (`Project.read_symbols`) the symbols are::

    {"generated": {"header.asm": <sha1>, "macros.asm": <sha1>, "main.asm": <sha1>},
     "names": {"0002A4": "Palette"},        # names you gave; every other name is derived
     "units": {                             # one entry per source file that is yours
        "000200": {"end": "000208", "hash": <sha1>, "name": "sub_000200"},
        "0002A4": {"class": "data", "end": "000308", "file": "data/palette.asm",
                   "name": "Palette"}}}

project.yaml stores them inside the map's segments (tools.project.segments),
keeping only what cannot be derived again.

Derived names: ``sub_``/``loc_`` + address for the map's code labels, the
region name for every non-code region (``data_``, ``jtbl_``, ``padding_``
+ address, or the fact's name) and the target template of the fact tables.

A unit without ``class`` is a code unit; without ``file`` it lives at
``68k/<bank>/<name>.asm``. ``hash`` is the hash of the
text the generator wrote (a *pristine* unit still has it). A region without a
unit is rendered inside ``main.asm``.
"""

from __future__ import annotations

from .facts import _value, address
from .project import regions_of

MAIN = "main.asm"


def unit_path(start: int, name: str) -> str:
    return f"68k/{start >> 16:02X}/{name}.asm"


def list_targets(data: bytes, item: dict) -> list[int]:
    """The targets of an offset table fact: a word count then word offsets."""
    base = address(item["start"])
    count = _value(data, base, 2) // 2
    return [base + _value(data, base + 2 * i, 2) for i in range(count)]


def default_names(project, data: bytes, rommap: dict) -> dict[int, str]:
    """Every name the map and the facts give, before any rename."""
    default: dict[int, str] = {}
    for text, kind in rommap["labels"].items():
        default[int(text, 16)] = f"{kind}_{text}"
    for g in regions_of(rommap):
        if g["class"] not in ("code", "vectors", "header"):
            default.setdefault(g["start"], g["name"])
    for item in project.facts:
        target = item.get("target")
        if item["kind"] == "table" and isinstance(target, dict):
            for index, at in enumerate(list_targets(data, item)):
                default.setdefault(at, target.get("name", item["name"] + "_{index:02X}")
                                   .format(index=index))
    return default


def expand_units(table: dict) -> dict[int, dict]:
    """Stored units as {address: {name, unit, end, class[, hash]}}."""
    units = {}
    for text, stored in table.get("units", {}).items():
        start = int(text, 16)
        unit = {"name": stored["name"], "end": stored["end"],
                "class": stored.get("class", "code"),
                "unit": stored.get("file") or unit_path(start, stored["name"])}
        if "hash" in stored:
            unit["hash"] = stored["hash"]
        units[start] = unit
    return units


def compact_units(units: dict[int, dict]) -> dict[str, dict]:
    """Units as stored: only the files that are yours, without derived keys."""
    stored = {}
    for start, unit in sorted(units.items()):
        if unit["unit"] == MAIN:
            continue
        entry = {"end": unit["end"], "name": unit["name"]}
        if unit["class"] != "code":
            entry["class"] = unit["class"]
        if unit["class"] != "code" or unit["unit"] != unit_path(start, unit["name"]):
            entry["file"] = unit["unit"]
        if "hash" in unit:
            entry["hash"] = unit["hash"]
        stored[f"{start:06X}"] = entry
    return stored


def resolve(default: dict[int, str], table: dict, units: dict[int, dict]) -> dict[int, str]:
    """The names in use: derived, then your renames, then the unit names."""
    given = {int(a, 16): n for a, n in table.get("names", {}).items()}
    given.update({a: u["name"] for a, u in units.items()})
    return {a: given.get(a, n) for a, n in default.items()}


def renames(names: dict[int, str], default: dict[int, str], units: dict[int, dict]) -> dict:
    """The names to store: those that differ from the derived ones and are not
    already carried by a unit."""
    return {f"{a:06X}": n for a, n in sorted(names.items())
            if n != default.get(a) and not (a in units and units[a]["name"] == n)}


def names_of(project, data: bytes) -> dict[int, str]:
    """The project's names in use, from its map, facts and stored symbols."""
    table = project.read_symbols()
    return resolve(default_names(project, data, project.read_map(data)), table,
                   expand_units(table))
