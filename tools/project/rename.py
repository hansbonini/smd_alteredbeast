"""Byte-neutral rename of a label, proven by the build.

``rename(project, rom, OLD, NEW)`` replaces OLD as a whole word in every
source file, renames a unit file named after it, and updates the symbols
in project.yaml (a unit's name and file, or a stored rename, and the hashes
of files that were pristine before, so they stay pristine). A fact named OLD is renamed too, in
the hand-written part of project.yaml (as text, so comments stay) and in the
map, so recon keeps producing the same map. The region's data and asset files
move to their new names, hand edits included. Then the build gate runs; if it
fails, every file is restored and the error is reported. The gate uses the
dump's bytes for every data and asset file, so even with edited ones the proof
is a MATCH with the dump.
"""

from __future__ import annotations

import copy
import re
from pathlib import Path

from tools.common import read_text, text_hash, write_text

from .assets import bank_files, decoded_of, write_source
from .build import gate, project_layout
from .errors import ProjectError
from .generate import GENERATED, check_name, sorted_keys
from .sources import read_asm
from .symbols import compact_units, default_names, expand_units, renames, resolve


def _word(name: str) -> re.Pattern:
    return re.compile(rf"(?<![\w.]){re.escape(name)}(?!\w)")


def _own_labels(name: str) -> re.Pattern:
    """The labels tools.project.sources builds from a region's name."""
    return re.compile(rf"(?<![\w.]){re.escape(name)}(?=_(?:base|(?:node|list|anim|frame|text)_\d+)\b)")


def _files(project, rom: bytes) -> tuple[dict[tuple[int, str], str], dict[str, str]]:
    """The data and asset file of every region, by its start and role, and the
    hash of each source file as the generator writes it now."""
    tree, names = project_layout(project, rom)
    files = {}
    for binary in tree.binaries:
        files[binary.start, "stored"] = binary.path
        if tree.form_path(binary):
            files[binary.start, "form"] = tree.form_path(binary)
    for start, asset in tree.banks.items():
        for path, (number, _) in bank_files(asset, decoded_of(rom, asset)).items():
            files[start, f"sample {number}"] = path
    files.update({(start, "source"): asset.path for start, asset in tree.sources.items()})
    return files, {asset.path: text_hash(write_source(rom, asset, names, tree.proven))
                   for asset in tree.sources.values()}


def _replace_strings(value, pattern: re.Pattern, new: str):
    """Every string inside a value, with the old name replaced."""
    if isinstance(value, str):
        return pattern.sub(new, value)
    if isinstance(value, list):
        return [_replace_strings(v, pattern, new) for v in value]
    if isinstance(value, dict):
        return {k: _replace_strings(v, pattern, new) for k, v in value.items()}
    return value


def rename(project, rom: bytes, old: str, new: str) -> str:
    check_name(new)
    src = project.build_path("main").parent
    symbols = copy.deepcopy(project.read_symbols())
    units = expand_units(symbols)
    default = default_names(project, rom, project.read_map(rom))
    names = resolve(default, symbols, units)
    in_use = dict(names)
    for at, unit in units.items():
        in_use.setdefault(at, unit["name"])
    where = [f"{a:06X}" for a, n in in_use.items() if n == old]
    if not where:
        raise ProjectError(f"{old} is not a name in the symbols of {project.file.name}")
    if new in in_use.values():
        raise ProjectError(f"{new} is already a name")
    before, drawn = _files(project, rom)
    included = [project.path(path) for path in drawn if project.path(path).is_file()]
    sources = sorted([*src.rglob("*.asm"), *included])
    texts = {path: read_asm(path) for path in sources}
    pattern_new, pattern_old = _word(new), _word(old)
    clash = [p for p, t in texts.items() if pattern_new.search(t)]
    if clash:
        raise ProjectError(f"{new} already appears in {clash[0].relative_to(project.root)}")

    def pristine(relative: str, recorded: str | None) -> bool:
        path = src / relative
        return recorded is not None and path in texts and text_hash(texts[path]) == recorded

    keep_unit = {a: pristine(u["unit"], u.get("hash")) for a, u in units.items()}
    keep_generated = {r: pristine(r, h) for r, h in symbols.get("generated", {}).items()
                      if r in GENERATED}

    # Snapshot for rollback: every file this may write, as bytes.
    touched = [*sources, project.file]
    snapshot = {path: path.read_bytes() for path in touched if path.is_file()}
    saved = copy.deepcopy(project.config), copy.deepcopy(project.generated)
    moved: list[tuple[Path, Path]] = []              # (from, to)

    def move(source: Path, target: Path) -> None:
        if target.exists() and not target.samefile(source):
            raise ProjectError(f"{target.relative_to(project.root)} already exists; "
                               f"move it away before renaming {old}")
        target.parent.mkdir(parents=True, exist_ok=True)
        source.rename(target)
        moved.append((source, target))

    try:
        for path, text in texts.items():
            changed = _own_labels(old).sub(new, pattern_old.sub(new, text))
            if changed != text:
                write_text(path, changed)
        for at, unit in units.items():
            if unit["name"] == old:
                unit["name"] = new
                path = Path(unit["unit"])
                if path.stem == old:
                    target = path.with_name(new + path.suffix)
                    move(src / path, src / target)
                    unit["unit"] = target.as_posix()
        for at in list(names):
            if names[at] == old:
                names[at] = new
        for at, unit in units.items():
            if keep_unit[at]:
                unit["hash"] = text_hash(read_text(src / unit["unit"]))
        for relative, keep in keep_generated.items():
            if keep:
                symbols["generated"][relative] = text_hash(read_text(src / relative))
        if pattern_old.search(project.head_text()):
            # A fact name reaches the map (region names, evidence), and facts
            # and assets refer to names (expressions, regions, palettes): rename
            # it in every string of both, so recon keeps producing the same map;
            # the names derived from it follow.
            expected = _replace_strings(project.config, pattern_old, new)
            project.write_generated(map=_replace_strings(project.read_map(rom), pattern_old, new))
            project.write_head(pattern_old.sub(new, project.head_text()))
            if project.config != expected:
                raise ProjectError(f"renaming {old} in {project.file.name} changed more than "
                                   f"its strings; rename it there by hand")
            default = default_names(project, rom, project.read_map(rom))
        symbols["names"] = renames(names, default, units)
        symbols["units"] = compact_units(units)
        project.write_generated(symbols=sorted_keys(symbols))

        after, redrawn = _files(project, rom)
        generated = symbols.setdefault("generated", {})
        for key, path in before.items():
            target = after.get(key, path)
            file = project.path(path)
            if target != path and file.is_file():
                move(file, project.path(target))
            if target != path and path in generated:
                generated[target] = generated.pop(path)
            if target in redrawn and generated.get(target) == drawn[path]:
                generated[target] = redrawn[target]
        project.write_generated(symbols=sorted_keys(symbols))
        outcome = gate(project, rom, use_dump=True)
        if not outcome.ok:
            raise ProjectError(f"the build no longer matches after renaming {old} to {new}; "
                               f"restored:\n{outcome.message}")
    except BaseException:
        for source, target in reversed(moved):
            target.rename(source)
        for path, data in snapshot.items():
            path.write_bytes(data)
        project.config, project.generated = saved
        raise
    return (f"renamed {old} to {new} at {', '.join(sorted(set(where)))}; "
            f"build still matches")
