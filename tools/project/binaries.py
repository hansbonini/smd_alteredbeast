"""The binary regions of a project and the file that wins for each.

Every region the source tree includes as bytes is a file ``data/<name>.bin``,
as it is in the ROM. A region may also have one editable form: the file of its
asset (tools.project.assets), or ``data/<name>.decompressed.bin`` when it is
compressed and has no asset.

`build_binary` decides what goes into the ROM. A file is edited when its
content differs from the dump's. Nothing edited: the dump's bytes. The form:
encoded again. The stored file: used as it is, if it still decodes. Both: they
must decode to the same bytes. Bytes the source writes as expressions (pointer
fields) are not the file's to change.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from tools.codecs import decode, encode
from tools.codecs.common import CodecError
from tools.common import sha1, text_hash

from .errors import ProjectError
from .expressions import SIZES as FIELD_SIZES
from .facts import address, prove
from .symbols import MAIN, expand_units

DATA = "data"
NOT_BINARY = ("code", "vectors", "header", "jumptable", "padding")
DEVICES = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)),
           *(f"lpt{i}" for i in range(1, 10))}


@dataclass
class Binary:
    name: str
    start: int
    end: int
    codec: str | None
    path: str                                   # from the project root
    fields: tuple[tuple[int, int], ...] = ()    # (offset, size) written as expressions

    @property
    def decoded_path(self) -> str:
        return f"{DATA}/{self.name}.decompressed.bin"


@dataclass
class Built:
    binary: Binary
    data: bytes             # what goes into the ROM, pad byte included
    decoded: bytes          # decoded bytes; without a codec, data before padding
    sources: list[str]      # edited files behind it; empty when untouched


def include_key(project, path: str) -> str:
    """A path from the project root as the sources write it."""
    source = project.build_path("main").parent
    return os.path.relpath(project.path(path), source).replace(os.sep, "/")


def digest(path: str, blob: bytes) -> str:
    """The hash recorded for a file; source text ignores its line endings."""
    if path.endswith((".asm", ".mml")):
        return text_hash(blob.decode("utf-8", errors="replace"))
    return sha1(blob, upper=False)


def untouched(path: str, blob: bytes, recorded: str | None, stored_edited: bool) -> bool:
    """Whether a file's content is the generator's, by what it recorded: the
    hash of the file drawn from the dump and, when ``data/<name>.bin`` was
    edited, also the hash of the one drawn from that edit. The second counts
    only while that edit is there: without it the file is its only copy."""
    hashes = (recorded or "").split()
    return digest(path, blob) in (hashes if stored_edited else hashes[:1])


def expression_fields(proven, name: str, start: int) -> tuple[tuple[int, int], ...]:
    """(offset, size) of the bytes of a region that its facts write as expressions."""
    for item in proven.exprs:
        if item["region"] == name:
            return tuple(sorted((address(f["at"]) - start, FIELD_SIZES[f["type"]])
                                for f in item["fields"]))
    for block in proven.blocks:
        if block.start == start and getattr(block, "links", None):
            return tuple((link.at - start, FIELD_SIZES[link.type]) for link in block.links)
    return ()


def check_file_names(names: list[str]) -> None:
    """Refuse names that a file system takes for another file or a device."""
    seen: dict[str, str] = {}
    for name in names:
        key = name.lower()
        if key in DEVICES:
            raise ProjectError(f"{name} cannot name a file (a device name on Windows): rename it")
        if key in seen:
            raise ProjectError(f"{seen[key]} and {name} differ only in case, so their files "
                               f"would collide: rename one")
        seen[key] = name


def binaries(project, rom: bytes, names: dict[int, str], regions: list[dict],
             sources: set[int], proven=None) -> list[Binary]:
    """The regions included as bytes; `sources` are the starts of the regions
    that are assembler source instead (palettes, sprite attributes)."""
    proven = proven or prove(rom, project.facts)
    tables = {item["name"] for item in project.facts if item["kind"] == "table"}
    units = expand_units(project.read_symbols())
    found = []
    for region in regions:
        start = region["start"]
        unit = units.get(start)
        if (region["class"] in NOT_BINARY or region.get("name") in tables or start in sources
                or (unit is not None and unit["unit"] != MAIN)):
            continue
        name = names.get(start, region.get("name"))
        found.append(Binary(name, start, region["end"], region.get("codec"),
                            f"{DATA}/{name}.bin", expression_fields(proven, name, start)))
    check_file_names([b.name for b in found])
    return found


def original(rom: bytes, binary: Binary) -> tuple[bytes, bytes]:
    """The region's bytes in the dump, stored and decoded."""
    stored = bytes(rom[binary.start:binary.end])
    return stored, _decode(binary, stored, "the dump")


def _decode(binary: Binary, stored: bytes, where: str) -> bytes:
    if binary.codec is None:
        return stored
    try:
        return bytes(decode(binary.codec, stored))
    except (CodecError, ValueError, IndexError) as exc:
        raise ProjectError(f"{binary.name}: {where} does not decode as {binary.codec}: "
                           f"{exc}") from exc


def stored_decoded(binary: Binary, stored: bytes) -> bytes:
    """The decoded bytes of an edited ``data/<name>.bin``."""
    return _decode(binary, stored, binary.path)


def _encode(binary: Binary, decoded: bytes, where: str) -> bytes:
    if binary.codec is None:
        return decoded
    try:
        stored = bytes(encode(binary.codec, decoded))
    except (CodecError, ValueError) as exc:
        raise ProjectError(f"{binary.name}: cannot encode {where} as {binary.codec}: "
                           f"{exc}") from exc
    if _decode(binary, stored, f"the encoded {where}") != decoded:
        raise ProjectError(f"{binary.name}: {where} encoded as {binary.codec} decodes to "
                           f"other bytes")
    return stored


def _check_fields(binary: Binary, data: bytes, stored: bytes, where: str) -> None:
    if not binary.fields:
        return
    last = max(offset + size for offset, size in binary.fields)
    if len(data) < last:
        raise ProjectError(f"{where}: {binary.name} holds pointer fields up to offset ${last:X}, "
                           f"so {len(data)} bytes are too few")
    for offset, size in binary.fields:
        if data[offset:offset + size] != stored[offset:offset + size]:
            raise ProjectError(f"{where}: the {size} bytes at offset ${offset:X} of "
                               f"{binary.name} are a pointer the source writes from a label; "
                               f"change its fact instead")


def build_binary(binary: Binary, rom: bytes, stored: bytes,
                 form: tuple[str, bytes] | None) -> Built:
    """What goes into the ROM, from the content of ``data/<name>.bin`` and the
    region's editable form (its path and decoded bytes)."""
    dump, dump_decoded = original(rom, binary)
    stored_edited = stored != dump
    form_edited = form is not None and form[1] != dump_decoded
    if not stored_edited and not form_edited:
        return Built(binary, dump, dump_decoded, [])
    if stored_edited:
        data, sources = bytes(stored), [binary.path]
        decoded = _decode(binary, data, binary.path)
        if form_edited:
            if form[1] != decoded:
                raise ProjectError(f"{binary.name}: {binary.path} and {form[0]} are both "
                                   f"edited and differ; keep one")
            sources.append(form[0])
    else:
        decoded, sources = bytes(form[1]), [form[0]]
        data = _encode(binary, decoded, form[0])
    _check_fields(binary, data, dump, sources[-1])
    if (len(data) - len(dump)) % 2:
        # An odd shift would put the code and the word-read data after it at
        # odd addresses; a decoder stops before this byte.
        data += b"\x00"
    return Built(binary, data, decoded, sources)
