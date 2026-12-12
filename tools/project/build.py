"""The build and its matching gate.

In order:

1. the dump is refused unless its size and SHA-1 are the pinned ones;
2. the map is validated (closed class set, exact partition of the image);
3. the source tree is assembled (binary regions come from ``data/`` via incbin)
   and the header checksum repaired, the only bytes allowed to differ before;
4. every compressed region of the map is decoded from the *assembled image*
   and must have the length and decoded size the map records;
5. the image is compared with the dump: the first differing address outside
   the checksum word is reported with both bytes and the owning region;
6. map, source and symbols agree: every name in use (derived from the map and
   the facts, then your renames and units) is assembled at its address, every
   code region starts a code unit, and a unit of its own file has the class of
   its region and stays inside it.

The bytes of every binary region come from its files (tools.project.binaries):
untouched, they are the dump's; a file whose content changed is an *edit*,
encoded again when the region is compressed. Palettes and sprite attributes
are source that main.asm includes; one that assembles to other bytes is an
edit too. An edit whose size changes by an odd count gets one pad byte, so
everything after it keeps its word alignment. With no edit the gate above runs
unchanged. With edits there is no dump comparison: the header's ROM end is the
expression ``RomEnd-1`` the generator writes, so it follows the image; the
checksum is repaired, the image goes to the output name with ``-mod`` before
the suffix, every edited region holds its new bytes at its assembled label,
every name in use is still assembled (addresses move), and the report lists
each edit with the shift it causes. The recomputed files are written to
``data/`` inside the build folder; the project's own ``data/`` is never changed.

With ``negative`` the source tree is copied to a scratch folder, the first
``nop`` of the first code unit (in address order) that has one becomes
``rts`` (same size), and the gate must fail inside that unit.
"""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from tools.assembler import AssemblerError, assemble
from tools.assembler.preprocessor import read_source
from tools.codecs import decode as codec_decode
from tools.codecs.common import CodecError
from tools.common import first_difference, sha1
from tools.common.rom import CHECKSUM_OFFSET, repair_checksum

from .assets import (Layout, bank_files, edit_bank, embedded_source, layout, moved_sections,
                     read_form, read_source_asset)
from .binaries import (DATA, Binary, Built, build_binary, include_key, original,
                       stored_decoded, untouched)
from .errors import ProjectError
from .project import owner, regions_of
from .recon import BASE_CLASSES, fact_classes, validate
from .sources import IDENTIFIER, read_asm, source_labels
from .symbols import default_names, expand_units, names_of, resolve


@dataclass
class Edit:
    name: str
    path: str
    old_size: int
    new_size: int
    at: int                     # region start in the dump


@dataclass
class Outcome:
    ok: bool
    message: str
    image: bytes = b""
    offset: int | None = None
    edits: list[Edit] = field(default_factory=list)
    built: list[Built] = field(default_factory=list)


INCBIN_FILE = re.compile(r'^\s*(?:\w+:)?\s*incbin\s+"([^"]+)"', re.IGNORECASE | re.MULTILINE)


def project_layout(project, rom: bytes) -> tuple[Layout, dict[int, str]]:
    names = names_of(project, rom)
    return layout(project, rom, names, regions_of(project.read_map(rom))), names


def dump_sources(text: str, project, rom: bytes, tree: Layout, names: dict[int, str]) -> str:
    """main.asm with the source drawn from the dump in place of the include of
    each palette, sprite attributes or text, so its labels are still there."""
    for asset in tree.sources.values():
        text = text.replace(f'include\t"{include_key(project, asset.path)}"',
                            embedded_source(rom, asset, names, tree.proven))
    return text


def other_labels(project, tree: Layout, names: dict[int, str], asset, text: str) -> dict[str, int]:
    """The labels `text` may use from the files of the other source assets."""
    used, labels = set(IDENTIFIER.findall(text)), {}
    for other in tree.sources.values():
        file = project.path(other.path)
        if other is not asset and file.is_file() and any(
                name.startswith(f"{other.name}_") for name in used):
            labels.update(source_labels(read_asm(file), other.path, other.start, other.name,
                                        names, other.folder))
    return labels


def follow_sections(text: str, tree: Layout, rom: bytes, edits: list[Built]) -> tuple[str, set]:
    """main.asm with the references ``Name+$n`` to a track or a voice table of
    an edited song or effect moved to its new place, and the references done."""
    done = set()
    for built in edits:
        binary, asset = built.binary, tree.forms.get(built.binary.start)
        if asset is None:
            continue
        for old, new in moved_sections(asset, bytes(rom[binary.start:binary.end]),
                                       built.decoded).items():
            place = f"{binary.name}+${old:X}"
            pattern = re.compile(rf"(?<![\w.]){re.escape(place)}(?![0-9A-Fa-f])")
            if pattern.search(text):
                done.add(place)
                text = pattern.sub(f"{binary.name}+(${new:X})", text)
    return text, done


def fixed_offsets(project, tree: Layout, edits: list[Built], done: set) -> list[str]:
    """Warnings: references ``Name+$n`` into a region whose size changed. They
    follow its start, not what moved inside it. Those in `done` were moved."""
    resized = [b.binary.name for b in edits if len(b.data) != b.binary.end - b.binary.start]
    if not resized:
        return []
    source = project.build_path("main").parent
    files = [(p.relative_to(source).as_posix(), p) for p in sorted(source.rglob("*.asm"))]
    files += [(a.path, project.path(a.path)) for a in tree.sources.values()]
    pattern = re.compile(r"(?<![\w.])(" + "|".join(map(re.escape, resized))
                         + r")\+\$[0-9A-Fa-f]+")
    found: dict[str, list[str]] = {}
    for label, path in files:
        for match in pattern.finditer(read_asm(path)):
            if label == "main.asm" and match.group(0) in done:
                continue
            place = f"{match.group(0)} in {label}"
            if place not in found.setdefault(match.group(1), []):
                found[match.group(1)].append(place)
    return [f"warning: check these offsets into {name}, they do not follow a move inside it: "
            + ", ".join(places[:6]) + (f" and {len(places) - 6} more" if len(places) > 6 else "")
            for name, places in found.items()]


def _read(project, path: str, name: str) -> bytes:
    file = project.path(path)
    if not file.is_file():
        raise ProjectError(f"{path}, a file of {name}, is missing: run generate")
    return file.read_bytes()


def rebuild(project, rom: bytes, tree: Layout, names: dict[int, str], main_text: str,
            use_dump: bool = False) -> tuple[dict[str, bytes], list[Built]]:
    """ROM bytes for every ``incbin`` file of main.asm, keyed as it writes
    them, and the edited regions. With `use_dump` no file is read.

    A file `generate` drew from an edit of ``data/<name>.bin`` is not a second
    edit while that one is there (tools.project.binaries.untouched)."""
    named = set(INCBIN_FILE.findall(main_text))
    recorded = project.read_symbols().get("generated", {})
    files, edits = {}, []
    for binary in tree.binaries:
        key = include_key(project, binary.path)
        dump = bytes(rom[binary.start:binary.end])
        if use_dump:
            files[key] = dump
            continue
        asset = tree.forms.get(binary.start)
        path = tree.form_path(binary)
        if key not in named:
            if asset is not None and project.path(path).is_file() and not untouched(
                    path, project.path(path).read_bytes(), recorded.get(path), False):
                raise ProjectError(f"{path} is edited, but main.asm does not include "
                                   f"{binary.path}: run generate")
            continue
        stored = _read(project, binary.path, binary.name)
        form = None
        if path is not None:
            blob = _read(project, path, binary.name)
            if not untouched(path, blob, recorded.get(path), stored != dump):
                form = (path, blob if asset is None else read_form(rom, asset, blob))
        bank = tree.banks.get(binary.start)
        if bank is not None:
            form = _bank_form(project, rom, binary, bank, stored, form, recorded)
        if form is None and stored == dump:
            files[key] = dump
            continue
        built = build_binary(binary, rom, stored, form)
        files[key] = built.data
        if built.sources:
            edits.append(built)
    for asset in tree.sources.values():
        if use_dump or f'"{include_key(project, asset.path)}"' not in main_text:
            continue
        blob = _read(project, asset.path, asset.name)
        if asset.kind != "text" and untouched(asset.path, blob, recorded.get(asset.path), False):
            continue                    # a text also changes with its character table
        text = read_asm(project.path(asset.path))
        data = read_source_asset(rom, asset, text, names,
                                 other_labels(project, tree, names, asset, text))
        if data != rom[asset.start:asset.end]:
            edits.append(Built(Binary(asset.name, asset.start, asset.end, None, asset.path),
                               data, data, [asset.path]))
    return files, sorted(edits, key=lambda built: built.binary.start)


def _bank_form(project, rom: bytes, binary: Binary, bank, stored: bytes,
               form: tuple[str, bytes] | None, recorded: dict) -> tuple[str, bytes] | None:
    """The region's decoded bytes with its edited WAVs in them, or `form` (its
    other editable file) when none is."""
    dump, decoded = original(rom, binary)
    changed = stored != dump or form is not None
    base = form[1] if form is not None else (stored_decoded(binary, stored) if changed
                                             else decoded)
    blobs = {}
    for path in bank_files(bank, decoded):
        blob = _read(project, path, binary.name)
        if not untouched(path, blob, recorded.get(path), changed):
            blobs[path] = blob
    edited = edit_bank(bank, decoded, base, blobs) if blobs else None
    if edited is None:
        return form
    return ", ".join([*([form[0]] if form is not None else []), *blobs]), edited


def pad_sources(text: str, project, tree: Layout, edits: list[Built]) -> str:
    """main.asm with one pad byte after each source asset whose size changed by
    an odd count."""
    for built in edits:
        at, size = built.binary.start, built.binary.end - built.binary.start
        if at in tree.sources and (len(built.decoded) - size) % 2:
            line = f'include\t"{include_key(project, built.binary.path)}"'
            text = text.replace(line, f"{line}\n\t\tdc.b\t$00")
            built.data = built.decoded + b"\x00"
    return text


def write_recomputed(project, edits: list[Built]) -> None:
    """The stored and decoded bytes of every edited binary region, in the
    build folder."""
    folder = project.build_path("output").parent / DATA
    if folder.exists():
        shutil.rmtree(folder)
    for built in edits:
        if built.binary.path == built.sources[-1] and built.binary.path.endswith(".asm"):
            continue
        folder.mkdir(parents=True, exist_ok=True)
        (folder / Path(built.binary.path).name).write_bytes(built.data)
        if built.binary.codec:
            (folder / Path(built.binary.decoded_path).name).write_bytes(built.decoded)


def mod_path(project) -> Path:
    output = project.build_path("output")
    return output.with_name(f"{output.stem}-mod{output.suffix}")


def assemble_tree(main: Path, rom: bytes, files: dict[str, bytes] | None = None,
                  text: str | None = None):
    result = assemble(read_source(main) if text is None else text, rom=rom, base_dir=str(main.parent),
                      files=files)
    return repair_checksum(result.image), result.symbols


def first_mismatch(image: bytes, rom: bytes) -> int | None:
    """None on a match, else the first differing address (checksum last)."""
    if image == rom:
        return None
    masked = bytearray(image)
    masked[CHECKSUM_OFFSET:CHECKSUM_OFFSET + 2] = rom[CHECKSUM_OFFSET:CHECKSUM_OFFSET + 2]
    offset = first_difference(bytes(masked), rom)
    if offset is None:
        offset = first_difference(image, rom)
    return len(rom) if offset is None else offset


def describe(offset: int, image: bytes, rom: bytes, regions: list[dict]) -> str:
    built = f"{image[offset]:02X}" if offset < len(image) else "--"
    want = f"{rom[offset]:02X}" if offset < len(rom) else "--"
    return (f"MISMATCH at {offset:06X}: built {built}, dump {want}, in "
            f"{owner(regions, offset)} (built {len(image)} bytes, dump {len(rom)})")


def check_streams(image: bytes, regions: list[dict]) -> list[str]:
    problems = []
    for g in regions:
        if "codec" not in g:
            continue
        start, end = g["start"], g["end"]
        try:
            output, used = codec_decode(g["codec"], image[start:], return_consumed=True)
        except CodecError as exc:
            problems.append(f"{g['name']} at {start:06X} no longer decodes: {exc}")
            continue
        if used != end - start or len(output) != g["decoded_size"]:
            problems.append(f"{g['name']} at {start:06X}: {used:#x} bytes decoding to "
                            f"{len(output):#x}, map says {end - start:#x} decoding to "
                            f"{g['decoded_size']:#x}")
    return problems


def check_symbols(names: dict[int, str], units: dict[int, dict], assembled: dict,
                  regions: list[dict]) -> list[str]:
    """Map <-> source <-> symbols: names in use and expanded units by address."""
    if not units:
        return ["no symbols: run generate first"]
    problems = []
    names = dict(names)
    for at, unit in units.items():
        names.setdefault(at, unit["name"])
    for at, name in sorted(names.items()):
        if assembled.get(name) != at:
            where = "missing" if name not in assembled else f"at {assembled[name]:06X}"
            problems.append(f"{name}: symbols say {at:06X}, assembled {where}")
    for g in regions:
        if g["class"] in ("vectors", "header"):
            continue
        unit = units.get(g["start"])
        if unit is None:
            if g["class"] == "code":
                problems.append(f"map region {g['name']} at {g['start']:06X} starts no unit")
        elif unit["class"] != g["class"]:
            problems.append(f"unit {unit['name']} is {unit['class']}, map region "
                            f"{g['name']} is {g['class']}")
    for at, unit in sorted(units.items()):
        end = int(unit["end"], 16)
        inside = [g for g in regions if g["start"] <= at < g["end"]]
        if not inside or end > inside[0]["end"]:
            problems.append(f"unit {unit['name']} {at:06X}-{end:06X} crosses a map region")
    return problems


def check_edited(project, rom: bytes, image: bytes, assembled: dict, tree: Layout,
                 edits: list[Built]) -> list[str]:
    """Edited build: every edited region holds its new bytes at its label, and
    every name in use is still assembled."""
    problems = []
    for built in edits:
        binary, at = built.binary, assembled.get(built.binary.name)
        if at is None:
            problems.append(f"{binary.name}: not assembled")
            continue
        if binary.start in tree.sources:
            continue                            # main.asm includes the file itself
        skip = {a for offset, size in binary.fields for a in range(offset, offset + size)}
        held = image[at:at + len(built.data)]
        if len(held) != len(built.data) or any(
                held[i] != byte for i, byte in enumerate(built.data) if i not in skip):
            problems.append(f"{binary.name} at {at:06X}: built bytes differ from "
                            f"{built.sources[-1]}")
        elif binary.codec and codec_decode(binary.codec, image[at:]) != built.decoded:
            problems.append(f"{binary.name} at {at:06X} no longer decodes to "
                            f"{built.sources[-1]}")
    table = project.read_symbols()
    units = expand_units(table)
    names = set(resolve(default_names(project, rom, project.read_map(rom)), table,
                        units).values())
    names |= {unit["name"] for unit in units.values()}
    problems += [f"{name}: missing from the assembly" for name in sorted(names)
                 if name not in assembled]
    return problems


def edit_report(edits: list[Edit], image: bytes, rom: bytes) -> list[str]:
    lines = [f"{e.name} ({e.path}): {e.old_size} -> {e.new_size} bytes, everything after "
             f"{e.at:06X} moves by {e.new_size - e.old_size:+d}" for e in edits]
    lines.append(f"size {len(image)} bytes (dump {len(rom)}, {len(image) - len(rom):+d})")
    return lines


def gate(project, rom: bytes, main: Path | None = None, use_dump: bool = False) -> Outcome:
    """With `use_dump` every data and asset file gives the dump's bytes, so the
    gate is the unedited MATCH path whatever those files hold."""
    rommap = project.read_map(rom)
    regions = regions_of(rommap)
    validate(regions, len(rom), BASE_CLASSES | fact_classes(project.facts))
    main = main or project.build_path("main")
    text = read_source(main)
    tree, names = project_layout(project, rom)
    files, built = rebuild(project, rom, tree, names, text, use_dump)
    text = dump_sources(text, project, rom, tree, names) if use_dump else pad_sources(
        text, project, tree, built)
    text, followed = follow_sections(text, tree, rom, built)
    edits = [Edit(b.binary.name, b.sources[-1], b.binary.end - b.binary.start, len(b.data),
                  b.binary.start) for b in built]
    try:
        image, assembled = assemble_tree(main, rom, files or None, text)
    except AssemblerError as exc:
        return Outcome(False, f"ASSEMBLY FAILED: {exc}", edits=edits)
    if edits:
        problems = check_edited(project, rom, image, assembled, tree, built)
        report = edit_report(edits, image, rom) + fixed_offsets(project, tree, built, followed)
        if problems:
            return Outcome(False, "EDITED BUILD FAILED:\n" + "\n".join(problems + report),
                           image, edits=edits)
        return Outcome(True, "\n".join([f"EDITED: {len(edits)} region(s) changed, checksum "
                                        f"{image[CHECKSUM_OFFSET]:02X}"
                                        f"{image[CHECKSUM_OFFSET + 1]:02X} repaired", *report]),
                       image, edits=edits, built=built)
    problems = check_streams(image, regions)
    offset = first_mismatch(image, rom)
    if offset is not None:
        message = describe(offset, image, rom, regions)
        if problems:
            message += "\n" + "\n".join(problems)
        return Outcome(False, message, image, offset)
    if problems:
        return Outcome(False, "\n".join(problems), image)
    if main == project.build_path("main"):
        table = project.read_symbols()
        units = expand_units(table)
        names = resolve(default_names(project, rom, rommap), table, units)
        problems = check_symbols(names, units, assembled, regions)
        if problems:
            shown = problems[:20] + ([f"... {len(problems) - 20} more"] if len(problems) > 20 else [])
            return Outcome(False, "SOURCE AND MAP DISAGREE:\n" + "\n".join(shown), image)
    return Outcome(True, f"MATCH sha1 {sha1(image, upper=False)} ({len(image)} bytes, checksum "
                         f"{image[CHECKSUM_OFFSET]:02X}{image[CHECKSUM_OFFSET + 1]:02X} repaired)",
                   image)


def build(project, rom: bytes) -> Outcome:
    """The gate, then the image: to the output when it matches the dump, to
    the ``-mod`` name when regions were edited (the output is never touched)."""
    outcome = gate(project, rom)
    write_recomputed(project, outcome.built)
    if outcome.ok:
        output = mod_path(project) if outcome.edits else project.build_path("output")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(outcome.image)
        if outcome.edits:
            outcome.message += f"\nwritten to {output}"
    return outcome


def _swap_first(work, code_units, old: str, new: str):
    """Replace the first `old` instruction (no operands) in the code units with
    `new`; (unit, start, end) of the unit changed, or None."""
    for at, unit in code_units:
        path = work / unit["unit"]
        lines = path.read_text(encoding="utf-8").split("\n")
        for index, line in enumerate(lines):
            code = line.split(";", 1)[0]
            if code.split() == [old] or code.split()[1:] == [old]:
                lines[index] = code.replace(old, new) + line[len(code):]
                path.write_text("\n".join(lines), encoding="utf-8")
                return unit, at, int(unit["end"], 16)
    return None


def negative(project, rom: bytes) -> Outcome:
    """Change one instruction in a scratch copy; the gate must fail there."""
    main = project.build_path("main")
    source = main.parent
    work = project.build_path("output").parent / "negative"
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(source, work)
    units = expand_units(project.read_symbols())
    code_units = [(at, unit) for at, unit in sorted(units.items()) if unit["class"] == "code"]
    # Same-size swaps, tried in order: 4E71 -> 4E75, then 4E75 -> 4E71.
    for old, new in (("nop", "rts"), ("rts", "nop")):
        changed = _swap_first(work, code_units, old, new)
        if changed is not None:
            unit, low, high = changed
            break
    else:
        raise ProjectError("negative test: no code unit has a nop or an rts to change")
    outcome = gate(project, rom, work / main.relative_to(source), use_dump=True)
    if outcome.ok:
        return Outcome(False, f"NEGATIVE TEST FAILED: changing {unit['name']} still matched")
    if outcome.offset is None or not low <= outcome.offset < high:
        return Outcome(False, f"NEGATIVE TEST FAILED: expected a mismatch in {unit['name']} "
                              f"{low:06X}-{high:06X}, got: {outcome.message}")
    return Outcome(True, f"negative test ok: {outcome.message}")
