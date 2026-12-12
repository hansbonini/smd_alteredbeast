"""Compare a project with an independent reference listing.

The reference is a disassembly listing of the same image, made by someone or
something else (an interactive disassembler export, an older project). It is
a cross-check, never an authority: where the two disagree, the evidence
decides.

Two steps:

* ``build_oracle`` assembles the listing with ``tools/assembler``; its image
  must equal the pinned dump. The assembly listing then says, per byte,
  whether the reference treats it as an instruction or as data; its labels
  and subroutine starts come from the same assembly, so every address is
  proven by the build, not read from a label's spelling.
* ``compare`` measures the project's map and symbols against that oracle.

A listing dialect says how to read subroutine starts and which fixups its
known export defects need. Fixups are applied in memory; the listing file is
never modified.

    ida      subroutine = first label after an "S U B R O U T I N E" banner
    plain    no subroutine starts (only bytes, instructions and labels)

    ida-pc-zero   ``x(pc),0(aN)`` -> ``x(pc),(aN)`` (the export writes the
                  zero displacement that the instruction does not have)

project.yaml may hold the defaults::

    reference: {dialect: ida, fixups: [ida-pc-zero],
                oracle: build/reference.json, report: build/compare.json}
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from tools.assembler import assemble
from tools.assembler.preprocessor import read_source
from tools.common import first_difference, sha1

from .errors import ProjectError
from .project import Project
from .symbols import names_of

ORACLE_FORMAT = "segacode-oracle/1"
NOT_DATA = ("code", "vectors", "header")
DATA_OPS = ("dc.", "dcb.", "ds.", "align", "even", "incbin", "cnop")
LABEL = re.compile(r"^([A-Za-z_.][\w.]*):")


@dataclass(frozen=True)
class Fixup:
    pattern: re.Pattern
    replacement: str
    description: str


@dataclass(frozen=True)
class Dialect:
    subroutine_banner: str | None = None
    default_fixups: tuple[str, ...] = field(default_factory=tuple)


FIXUPS = {
    "ida-pc-zero": Fixup(re.compile(r"\(pc\),0\((a[0-7])\)", re.IGNORECASE), r"(pc),(\1)",
                         "x(pc),0(aN) written for x(pc),(aN)"),
}

DIALECTS = {
    "ida": Dialect(subroutine_banner="S U B\tR O U T\tI N E", default_fixups=("ida-pc-zero",)),
    "plain": Dialect(),
}


def _settings(project: Project, dialect: str | None, fixups: list[str] | None) -> tuple[str, list[str]]:
    config = project.config.get("reference", {})
    name = dialect or config.get("dialect", "plain")
    if name not in DIALECTS:
        raise ProjectError(f"unknown listing dialect {name!r} (known: {', '.join(sorted(DIALECTS))})")
    if fixups is None:
        fixups = config.get("fixups", list(DIALECTS[name].default_fixups))
    for fix in fixups:
        if fix not in FIXUPS:
            raise ProjectError(f"unknown fixup {fix!r} (known: {', '.join(sorted(FIXUPS))})")
    return name, list(fixups)


def oracle_path(project: Project) -> Path:
    return project.path(project.config.get("reference", {}).get("oracle", "build/reference.json"))


def report_path(project: Project) -> Path:
    return project.path(project.config.get("reference", {}).get("report", "build/compare.json"))


def build_oracle(listing: Path, rom: bytes, dialect: str = "plain",
                 fixups: list[str] | tuple[str, ...] = ()) -> dict:
    """Assemble the reference listing and record what it says about every byte."""
    if dialect not in DIALECTS:
        raise ProjectError(f"unknown listing dialect {dialect!r}")
    listing = Path(listing)
    if not listing.is_file():
        raise ProjectError(f"no reference listing at {listing}")
    text = read_source(listing)
    applied = {}
    for name in fixups:
        fix = FIXUPS[name]
        text, applied[name] = fix.pattern.subn(fix.replacement, text)
    try:
        result = assemble(text, fill=0)
    except Exception as exc:  # the assembler's own errors carry the line
        raise ProjectError(f"reference listing does not assemble: {exc}") from exc
    if result.image != rom:
        if len(result.image) != len(rom):
            where = f"size {len(result.image)} instead of {len(rom)}"
        else:
            where = f"first difference at 0x{first_difference(result.image, rom):06X}"
        raise ProjectError(f"reference listing does not rebuild the dump: {where}")

    code = bytearray(len(rom))  # 1 = instruction byte, 2 = first byte
    for entry in result.listing:
        if entry.length <= 0 or entry.mnemonic.lower().startswith(DATA_OPS):
            continue
        for i in range(entry.address, entry.address + entry.length):
            code[i] = 1
        code[entry.address] = 2

    lines = text.split("\n")
    defined = {m.group(1) for m in (LABEL.match(line) for line in lines) if m}
    symbols = {name: value for name, value in result.symbols.items()
               if name in defined and 0 <= value < len(rom)}
    banner = DIALECTS[dialect].subroutine_banner
    subroutines = {}
    if banner:
        for index, line in enumerate(lines):
            if banner not in line:
                continue
            for follow in lines[index + 1:index + 8]:
                match = LABEL.match(follow)
                if match:
                    if match.group(1) in symbols:
                        subroutines[symbols[match.group(1)]] = match.group(1)
                    break

    return {
        "format": ORACLE_FORMAT,
        "reference": listing.name,
        "listing_sha1": sha1(listing.read_bytes(), upper=False),
        "sha1": sha1(rom, upper=False),
        "dialect": dialect,
        "fixups": applied,
        "code_bytes": sum(1 for flag in code if flag),
        "code_map": "".join("1" if flag else "0" for flag in code),
        "instruction_starts": [i for i, flag in enumerate(code) if flag == 2],
        "subroutines": {f"{a:06X}": n for a, n in sorted(subroutines.items())},
        "labels": sorted([f"{v:06X}", n] for n, v in symbols.items()),
    }


def load_oracle(path: Path, rom: bytes) -> dict:
    if not path.is_file():
        raise ProjectError(f"no oracle at {path}: run compare with --reference LISTING once")
    oracle = json.loads(path.read_text(encoding="utf-8"))
    if oracle.get("format") != ORACLE_FORMAT:
        raise ProjectError(f"{path}: not a {ORACLE_FORMAT} oracle; rebuild it with --reference")
    if oracle["sha1"] != sha1(rom, upper=False):
        raise ProjectError(f"{path}: oracle was built for another image ({oracle['sha1']})")
    return oracle


def _runs(mask: list[bool]) -> list[tuple[int, int]]:
    out, start = [], None
    for index, flag in enumerate(mask + [False]):
        if flag and start is None:
            start = index
        elif not flag and start is not None:
            out.append((start, index))
            start = None
    return out


def _our_code(rommap: dict, data: bytes) -> tuple[list[bool], set[int]]:
    from tools.disassembler.api import decode

    code, starts = [False] * len(data), set()
    for g in rommap["regions"]:
        if g["class"] != "code":
            continue
        address, end = int(g["start"], 16), int(g["end"], 16)
        while address < end:
            record = decode(data[address:end], address=address, count=1).records[0]
            starts.add(address)
            for i in range(address, address + record.length):
                code[i] = True
            address += record.length
    return code, starts


def compare(project: Project, data: bytes, oracle: dict, largest: int = 15) -> dict:
    """Measure the project's map and symbols against a reference oracle."""
    rommap = project.read_map(data)
    names = names_of(project, data)
    if len(oracle["code_map"]) != len(data):
        raise ProjectError("oracle and image differ in size")

    ref_code = [c == "1" for c in oracle["code_map"]]
    ref_starts = set(oracle["instruction_starts"])
    our_code, our_starts = _our_code(rommap, data)

    missed = [a and not b for a, b in zip(ref_code, our_code)]
    extra = [b and not a for a, b in zip(ref_code, our_code)]
    misaligned = sorted(a for a in our_starts if a not in ref_starts and ref_code[a])

    ref_sub_names = {int(a, 16): n for a, n in oracle["subroutines"].items()}
    ref_subs = set(ref_sub_names)
    our_subs = {int(a, 16) for a, kind in rommap.get("labels", {}).items() if kind == "sub"}
    ref_labels = {int(a, 16) for a, _ in oracle["labels"]}
    ref_code_labels = {a for a in ref_labels if ref_code[a]}
    our_labels = set(names)
    data_starts = {int(g["start"], 16) for g in rommap["regions"] if g["class"] not in NOT_DATA}
    label_names = {}
    for address, name in oracle["labels"]:
        label_names.setdefault(int(address, 16), name)

    def where(address: int) -> str:
        known = ref_subs or set(label_names)
        names = ref_sub_names or label_names
        best = max((a for a in known if a <= address), default=None)
        return f"{names[best]}+{address - best:X}" if best is not None else "?"

    by_length = lambda r: (r[0] - r[1], r[0])  # noqa: E731 - longest first, then address
    return {
        "reference": oracle["reference"],
        "dialect": oracle["dialect"],
        "fixups": oracle["fixups"],
        "code_bytes": {"reference": sum(ref_code), "ours": sum(our_code),
                       "agreed": sum(1 for a, b in zip(ref_code, our_code) if a and b),
                       "missed": sum(missed), "extra": sum(extra)},
        "instructions": {"reference": len(ref_starts), "ours": len(our_starts),
                         "agreed": len(our_starts & ref_starts),
                         "misaligned": [f"{a:06X}" for a in misaligned]},
        "subroutines": {"reference": len(ref_subs), "ours": len(our_subs),
                        "agreed": len(ref_subs & our_subs),
                        "ours_labelled_by_reference": len(our_subs & ref_labels)},
        "labels": {"reference_code_labels": len(ref_code_labels),
                   "found": len(ref_code_labels & our_labels),
                   "data_starts_ours": len(data_starts),
                   "data_starts_labelled_by_reference": len(data_starts & ref_labels)},
        "largest_missed_code": [[f"{s:06X}", f"{e:06X}", e - s, where(s)]
                                for s, e in sorted(_runs(missed), key=by_length)[:largest]],
        "largest_extra_code": [[f"{s:06X}", f"{e:06X}", e - s]
                               for s, e in sorted(_runs(extra), key=by_length)[:largest]],
    }


def run_compare(project: Project, data: bytes, listing=None, dialect: str | None = None,
                fixups: list[str] | None = None) -> tuple[dict, dict]:
    """Build (with a listing) or load the oracle, compare, write both files."""
    path = oracle_path(project)
    if listing is not None:
        name, fixes = _settings(project, dialect, fixups)
        oracle = build_oracle(Path(listing), data, name, fixes)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((json.dumps(oracle, sort_keys=True) + "\n").encode("utf-8"))
    else:
        if dialect is not None or fixups is not None:
            raise ProjectError("--dialect and --fixup apply when the oracle is built: give --reference")
        oracle = load_oracle(path, data)
    report = compare(project, data, oracle)
    out = report_path(project)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(report, indent=1) + "\n").encode("utf-8"))
    return oracle, report


def _ratio(part: int, whole: int) -> str:
    return f"{part}/{whole} ({100.0 * part / whole:.1f}%)" if whole else f"{part}/0"


def summary(report: dict, shown: int = 10) -> str:
    c, i, s, lab = (report["code_bytes"], report["instructions"], report["subroutines"],
                    report["labels"])
    lines = [
        f"code bytes   : agreed {_ratio(c['agreed'], c['reference'])} of the reference; "
        f"missed {c['missed']}, extra {c['extra']} (ours {c['ours']})",
        f"instructions : agreed {_ratio(i['agreed'], i['reference'])}; ours {i['ours']}, "
        f"misaligned {len(i['misaligned'])}" + (f" ({', '.join(i['misaligned'][:5])})"
                                                 if i["misaligned"] else ""),
    ]
    if s["reference"]:
        lines.append(f"subroutines  : recall {_ratio(s['agreed'], s['reference'])}, "
                     f"precision {_ratio(s['agreed'], s['ours'])}; "
                     f"ours at a reference label {_ratio(s['ours_labelled_by_reference'], s['ours'])}")
    else:
        lines.append(f"subroutines  : the {report['dialect']} dialect names none; "
                     f"ours at a reference label {_ratio(s['ours_labelled_by_reference'], s['ours'])}")
    lines.append(f"code labels  : found {_ratio(lab['found'], lab['reference_code_labels'])}")
    lines.append(f"data starts  : {_ratio(lab['data_starts_labelled_by_reference'], lab['data_starts_ours'])} "
                 "also labelled by the reference")
    if report["largest_missed_code"]:
        lines.append("largest missed code ranges:")
        lines += [f"  {s}-{e} {n:6d} bytes  {w}" for s, e, n, w in report["largest_missed_code"][:shown]]
    if report["largest_extra_code"]:
        lines.append("largest extra code ranges:")
        lines += [f"  {s}-{e} {n:6d} bytes" for s, e, n in report["largest_extra_code"][:shown]]
    return "\n".join(lines)
