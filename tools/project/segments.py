"""The generated part of project.yaml: segments, in ROM order.

project.yaml keeps the map and the symbols together, one segment per map
region, and only what cannot be derived again::

    segments:                   # each segment ends where the next one starts
    - {start: 0x000000, type: vectors, evidence: 68000 vector table}
    - start: 0x000200
      type: code
      evidence: executed in the CDL runs
      units: {0x000200: <sha1>, 0x000208: <sha1>}
    - {start: 0x0002A4, type: data, evidence: referenced by 00021A, file: data/palette.asm}
    - {start: 0x00044C, type: jumptable, jump: 0x000446, evidence: ...}
    names: {0x0002A4: Palette}  # names you gave; every other name is derived
    generated: {header.asm: <sha1>, macros.asm: <sha1>, main.asm: <sha1>}
    stats: {...}                # what recon counted
    detached: {...}             # units that no longer fit the map (until generate)

Derived on reading:

* ``end``: the next segment's start (the last one ends at the end of the dump);
* ``name``: written only when it is not the default for the type
  (`tools.project.project.region_name`);
* ``tier``: written only when it is not the default for the type (``raw`` for
  data, ``traced`` for jump tables, ``confirmed`` for the rest);
* the code labels: every key of a code segment's ``units`` is a routine
  (``sub``); the ``loc`` labels are found again from the bytes
  (`tools.project.recon.code_labels`);
* a code unit spans from its key to the next key (or the segment end) and
  lives at ``68k/<bank>/<name>.asm``; its value is the hash of the text the
  generator wrote, ``null`` while no unit file exists yet, or a mapping
  (``hash``, ``file``) for a unit with another file or no recorded hash;
* a non-code segment with ``file`` is a unit that is yours (``hash`` when it
  has one); every other one is rendered inside ``main.asm``.

A unit whose range, type or file the map no longer gives (recon changed the
map after generate wrote it) is kept as recorded in ``detached``, so generate
can still tell whether it is pristine and report what no longer fits.

In memory the tools keep the map (`tools.project.recon.build_map`) and the
symbols (`tools.project.symbols`) as before, with hex string addresses;
`decode` and `encode` translate.
"""

from __future__ import annotations

from tools.common.yamlfile import Hex

from .errors import MapError, ProjectError
from .project import region_name
from .symbols import compact_units, expand_units, unit_path

SECTIONS = ("segments", "names", "generated", "stats", "detached")
TIERS = {"data": "raw", "jumptable": "traced"}
ADDRESS_STATS = ("indirect_unresolved", "dropped_overlaps")
_REGION_ONLY = ("start", "end", "class", "name", "evidence", "tier")


def default_tier(cls: str) -> str:
    return TIERS.get(cls, "confirmed")


def _hex(text: str) -> Hex:
    return Hex(int(text, 16))


def _text(value) -> str:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ProjectError(f"{value!r} is not an address (write it as 0x...)")
    return f"{value:06X}"


# -- reading ---------------------------------------------------------------

def decode(sections: dict, size: int, map_format: str) -> dict:
    """{"map": map without labels, "functions": [...], "symbols": {...}} from
    the stored sections (map only when there are segments)."""
    names = {_text(a): n for a, n in (sections.get("names") or {}).items()}
    units: dict[str, dict] = {}
    out: dict = {}
    segments = sections.get("segments")
    if segments is not None:
        regions, functions = [], []
        for index, seg in enumerate(segments):
            start = seg["start"]
            end = segments[index + 1]["start"] if index + 1 < len(segments) else size
            if end <= start:
                raise MapError(f"segment {_text(start)} does not end after it starts")
            cls = seg["type"]
            region = {"start": _text(start), "end": f"{end:06X}", "class": cls}
            for key, value in seg.items():
                if key in ("start", "type", "units", "file", "hash"):
                    continue
                region[key] = _text(value) if key == "jump" else value
            region.setdefault("tier", default_tier(cls))
            regions.append(region)
            if cls == "code":
                keys = sorted(seg.get("units") or {})
                if not keys or keys[0] != start:
                    raise MapError(f"code segment {_text(start)} has no unit at its start")
                for at, after in zip(keys, keys[1:] + [end]):
                    functions.append(at)
                    value = seg["units"][at]
                    if value is None:
                        continue
                    entry = {"end": f"{after:06X}",
                             "name": names.get(_text(at), f"sub_{at:06X}")}
                    if isinstance(value, dict):
                        entry.update({k: value[k] for k in ("file", "hash") if k in value})
                    else:
                        entry["hash"] = value
                    units[_text(at)] = entry
            elif "file" in seg:
                entry = {"class": cls, "end": f"{end:06X}", "file": seg["file"],
                         "name": names.get(_text(start))
                         or seg.get("name") or region_name(cls, start)}
                if "hash" in seg:
                    entry["hash"] = seg["hash"]
                units[_text(start)] = entry
        stats = dict(sections.get("stats") or {})
        for key in ADDRESS_STATS:
            if key in stats:
                stats[key] = [_text(a) for a in stats[key]]
        out["map"] = {"format": map_format, "regions": regions, "stats": stats}
        out["functions"] = functions
    for at, record in (sections.get("detached") or {}).items():
        entry = dict(record, end=_text(record["end"]))
        units[_text(at)] = entry
    names = {a: n for a, n in names.items() if not (a in units and units[a]["name"] == n)}
    out["symbols"] = {"generated": dict(sections.get("generated") or {}),
                      "names": names, "units": dict(sorted(units.items()))}
    return out


# -- writing ---------------------------------------------------------------

def encode(rommap: dict | None, functions, symbols: dict | None) -> dict:
    """The stored sections for a map (with its routine starts) and symbols."""
    symbols = symbols or {}
    names = {int(a, 16): n for a, n in (symbols.get("names") or {}).items()}
    units = expand_units(symbols)
    detached: dict[int, dict] = {}
    out: dict = {}
    if rommap is not None:
        functions = sorted(set(functions))
        segments = []
        for g in rommap["regions"]:
            start, end, cls = int(g["start"], 16), int(g["end"], 16), g["class"]
            seg = {"start": Hex(start), "type": cls}
            if "name" in g:
                seg["name"] = g["name"]
            for key, value in g.items():
                if key not in _REGION_ONLY:
                    seg[key] = _hex(value) if key == "jump" else value
            if "evidence" in g:
                seg["evidence"] = g["evidence"]
            if g.get("tier", default_tier(cls)) != default_tier(cls):
                seg["tier"] = g["tier"]
            if cls == "code":
                keys = [a for a in functions if start <= a < end]
                if not keys or keys[0] != start:
                    raise MapError(f"code region {start:06X} does not start a routine")
                seg["units"] = {}
                for at, after in zip(keys, keys[1:] + [end]):
                    unit = units.get(at)
                    fits = (unit is not None and unit["class"] == "code"
                            and int(unit["end"], 16) == after)
                    if not fits:
                        seg["units"][Hex(at)] = None
                        continue
                    _own_name(names, at, unit["name"], f"sub_{at:06X}")
                    value = {}
                    if unit["unit"] != unit_path(at, unit["name"]):
                        value["file"] = unit["unit"]
                    if "hash" in unit:
                        value["hash"] = unit["hash"]
                    seg["units"][Hex(at)] = value["hash"] if set(value) == {"hash"} else value
                    del units[at]
            else:
                unit = units.get(start)
                if (unit is not None and unit["class"] == cls and int(unit["end"], 16) == end
                        and unit["unit"] != "main.asm"):
                    _own_name(names, start, unit["name"],
                              g.get("name") or region_name(cls, start))
                    seg["file"] = unit["unit"]
                    if "hash" in unit:
                        seg["hash"] = unit["hash"]
                    del units[start]
            segments.append(seg)
        out["segments"] = segments
    detached = {at: u for at, u in units.items() if u["unit"] != "main.asm"}
    out["names"] = {Hex(a): n for a, n in sorted(names.items())}
    out["generated"] = dict(symbols.get("generated") or {})
    if rommap is not None:
        stats = dict(rommap.get("stats") or {})
        for key in ADDRESS_STATS:
            if key in stats:
                stats[key] = [_hex(a) for a in stats[key]]
        out["stats"] = stats
    if detached:
        out["detached"] = {_hex(a): _addresses(record)
                           for a, record in compact_units(detached).items()}
    return out


def _own_name(names: dict, at: int, name: str, default: str) -> None:
    """A unit's name is stored with the names when it is not the derived one."""
    if name == default:
        names.pop(at, None)
    else:
        names[at] = name


def _addresses(record: dict) -> dict:
    return {k: (_hex(v) if k == "end" else v) for k, v in record.items()}
