"""A disassembly project: one project.yaml and the paths it names.

project.yaml (``segacode-project/4``) is the single file that drives the
disassembly and the build. The part above the generated marker is yours and
is never rewritten (comments and layout stay); the sections below it are
written by the tools::

    format: segacode-project/4
    rom:   {title: ..., revision: REV00, size: 524288, sha1: ...,
            not_supported: {REV01: ...}}
    cpu: m68k
    evidence: {cdl: evidence/cdl, inputs: evidence/inputs}
    scenarios: {...}            # tools.project.evidence
    reference: {...}            # tools.project.compare
    build: {main: src/main.asm, output: build/game.bin}
    facts: [...]                # tools.project.facts
    # Generated below by tools.project ...
    segments: [...]             # the map and the units (tools.project.segments)
    names: {...}                # your names
    generated: {...}            # hashes of the generated files
    stats: {...}                # what recon counted
    detached: {...}             # units the map no longer fits (only until generate)

Only what cannot be derived again is stored (see tools.project.segments).
In memory the tools see the map (written by recon, `read_map`) and the
symbols (written by generate and rename, `read_symbols`), with hex string
addresses as before.

Every path is relative to the project directory. Addresses are hex integers
(``0x000200``, `tools.common.yamlfile`). The ROM is never stored: the user
brings it, and it is refused unless its size and SHA-1 match.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from tools.common import sha1
from tools.common.text import read_text, write_text
from tools.common.yamlfile import YamlError, dump, load

from .errors import ProjectError

FORMAT = "segacode-project/4"
FILE = "project.yaml"
GENERATED = ("map", "symbols")
SECTIONS = ("segments", "names", "generated", "stats", "detached")
MARKER_PREFIX = "# Generated below by tools.project"
MARKER = (f"{MARKER_PREFIX} (recon writes the map; generate and rename the units and "
          f"names). Do not edit.")
_TOP_KEY = re.compile(r"^([A-Za-z_][\w-]*)\s*:")


def _split(text: str, where: Path) -> tuple[str, str]:
    """The hand-written head and the generated tail of the project text."""
    lines = text.split("\n")
    cut = len(lines)
    for index, line in enumerate(lines):
        key = _TOP_KEY.match(line)
        if line.startswith(MARKER_PREFIX) or (key and key.group(1) in SECTIONS):
            cut = index
            break
    for line in lines[cut:]:
        key = _TOP_KEY.match(line)
        if key and key.group(1) not in SECTIONS:
            raise ProjectError(f"{where}: {key.group(1)!r} is below the generated sections; "
                               f"move it above them")
    head = "\n".join(lines[:cut]).rstrip("\n")
    return head + "\n", "\n".join(lines[cut:])


@dataclass
class Project:
    root: Path
    config: dict
    file: Path
    generated: dict = field(default_factory=dict)      # {"map": ..., "symbols": ...}
    rom: bytes | None = None
    _labels: tuple | None = None

    @classmethod
    def load(cls, root) -> "Project":
        root = Path(root)
        path = root / FILE if root.is_dir() else root
        if not path.is_file():
            raise ProjectError(f"no {FILE} at {path}")
        try:
            document = load(read_text(path), str(path)) or {}
        except YamlError as exc:
            raise ProjectError(str(exc)) from None
        if not isinstance(document, dict):
            raise ProjectError(f"{path}: expected a mapping at the top")
        if document.get("format") != FORMAT:
            raise ProjectError(f"{path}: format is {document.get('format')!r}, expected {FORMAT}")
        for key in ("rom", "build"):
            if key not in document:
                raise ProjectError(f"{path}: missing {key!r}")
        if document.get("cpu", "m68k") != "m68k":
            raise ProjectError(f"{path}: only the m68k CPU is supported")
        sections = {key: document.pop(key) for key in SECTIONS if key in document}
        generated = {}
        if sections:
            from .recon import MAP_FORMAT
            from .segments import decode
            try:
                decoded = decode(sections, document["rom"]["size"], MAP_FORMAT)
            except (KeyError, TypeError, AttributeError) as exc:
                raise ProjectError(f"{path}: malformed generated sections ({exc!r})") from None
            generated["symbols"] = decoded["symbols"]
            if "map" in decoded:
                generated["map"] = dict(decoded["map"], functions=decoded["functions"])
        return cls(path.parent, document, path, generated)

    @property
    def identity(self) -> dict:
        return self.config["rom"]

    @property
    def facts(self) -> list[dict]:
        return self.config.get("facts", [])

    def path(self, relative: str) -> Path:
        return self.root / relative

    @property
    def cdl_dir(self) -> Path | None:
        cdl = self.config.get("evidence", {}).get("cdl")
        return self.path(cdl) if cdl else None

    def build_path(self, key: str) -> Path:
        return self.path(self.config["build"][key])

    def load_rom(self, path) -> bytes:
        """The user's dump, refused before anything else unless it is the pinned one."""
        identity = self.identity
        path = Path(path)
        if not path.is_file():
            raise ProjectError(f"no dump at {path}: supply your own {identity['revision']} "
                               f"image (sha1 {identity['sha1']}); none is stored in the project")
        data = path.read_bytes()
        digest = sha1(data, upper=False)
        if digest == identity["sha1"] and len(data) == identity["size"]:
            self.rom = data
            return data
        for name, other in identity.get("not_supported", {}).items():
            if digest == other:
                raise ProjectError(f"refusing {path.name}: it is {name}, which this project "
                                   f"does not support (pinned {identity['revision']})")
        raise ProjectError(f"refusing {path.name}: sha1 {digest} ({len(data)} bytes) is not "
                           f"the pinned {identity['revision']} {identity['sha1']}")

    # -- generated sections --------------------------------------------------
    def read_map(self, data: bytes | None = None) -> dict:
        """The map. With the dump (given, or the one load_rom accepted) it has
        its labels too, found again from the bytes of the code regions."""
        if "map" not in self.generated:
            raise ProjectError(f"no map in {self.file.name}: run recon first")
        stored = self.generated["map"]
        rommap = {k: v for k, v in stored.items() if k != "functions"}
        data = data if data is not None else self.rom
        if data is None:
            return rommap
        from .recon import code_labels
        key = (hash(bytes(data)), tuple(stored["functions"]),
               tuple((g["start"], g["end"]) for g in stored["regions"] if g["class"] == "code"))
        if self._labels is None or self._labels[0] != key:
            labels = code_labels(data, regions_of(stored), stored["functions"])
            self._labels = (key, {f"{a:06X}": k for a, k in labels.items()})
        rommap["labels"] = dict(self._labels[1])
        return rommap

    def read_symbols(self) -> dict:
        return self.generated.get("symbols") or {"generated": {}, "names": {}, "units": {}}

    def write_generated(self, **sections) -> None:
        """Replace generated sections (map, symbols) and keep the rest of the
        file, comments and line endings included, exactly as it is."""
        unknown = set(sections) - set(GENERATED)
        if unknown:
            raise ProjectError(f"not a generated section: {', '.join(sorted(unknown))}")
        head, _ = _split(read_text(self.file), self.file)
        if "map" in sections:
            rommap = sections["map"]
            if not rommap:
                self.generated.pop("map", None)
            else:
                if "labels" in rommap:
                    functions = sorted(int(a, 16) for a, k in rommap["labels"].items()
                                       if k == "sub")
                elif "map" in self.generated:
                    functions = self.generated["map"]["functions"]
                else:
                    raise ProjectError("a new map needs its labels")
                stored = {k: v for k, v in rommap.items() if k != "labels"}
                self.generated["map"] = dict(stored, functions=functions)
        if "symbols" in sections:
            self.generated["symbols"] = sections["symbols"]
        self._write(head)

    def write_head(self, head: str) -> None:
        """Replace the hand-written part (used by rename); it must still parse
        to a project with the same generated sections."""
        self._write(head.rstrip("\n") + "\n")
        reloaded = Project.load(self.file)
        self.config = reloaded.config

    def _write(self, head: str) -> None:
        from .segments import encode
        stored = self.generated.get("map")
        rommap = {k: v for k, v in stored.items() if k != "functions"} if stored else None
        tail = {}
        if rommap is not None or self.generated.get("symbols"):
            tail = encode(rommap, stored["functions"] if stored else (),
                          self.generated.get("symbols"))
        text = head + (f"\n{MARKER}\n{dump(tail)}" if tail else "")
        write_text(self.file, text, default="\n")

    def head_text(self) -> str:
        return _split(read_text(self.file), self.file)[0]


DEFAULT_NAMES = {"vectors": "Vectors", "header": "Header", "code": "code_{:06X}",
                 "data": "data_{:06X}", "jumptable": "jtbl_{:06X}", "padding": "padding_{:06X}"}


def region_name(cls: str, start: int) -> str | None:
    """The name a region of this class gets unless the map stores another."""
    template = DEFAULT_NAMES.get(cls)
    return template.format(start) if template else None


def regions_of(rommap: dict) -> list[dict]:
    """Map regions with integer start and end, and their name."""
    regions = []
    for g in rommap["regions"]:
        start = int(g["start"], 16)
        region = dict(g, start=start, end=int(g["end"], 16))
        region.setdefault("name", region_name(g["class"], start))
        regions.append(region)
    return regions


def owner(regions: list[dict], at: int) -> str:
    for g in regions:
        if g["start"] <= at < g["end"]:
            return f"{g.get('name', g['class'])} ({g['class']} {g['start']:06X}-{g['end']:06X})"
    return "outside the map"
