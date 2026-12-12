"""Palettes and sprite attributes as assembler source.

`source_text` writes a region as a file of its own from the nodes its tree fact
proves: labels on the nodes (one that starts inside another included), offsets as label
differences and pointers as labels (so an entry can be added or moved), colours as words and sprite pieces one per line. Bytes no
offset reaches stay as ``dc.b``. The region's own label is in main.asm; the
file uses ``<name>_base``. `source_bytes` assembles such a file on its own.
"""

from __future__ import annotations

from bisect import bisect_right

from tools.assembler import AssemblerError, assemble
from tools.assembler.preprocessor import read_source

from .errors import ProjectError
from .expressions import IDENTIFIER

KINDS = ("palette", "sprites")
LABELS = {"palette": ("node", "list"), "sprites": ("anim", "frame")}
INTRO = {"palette": "colour words $0BGR (even digits 0-E); the other bits are the loader's",
         "sprites": "animations (offsets to frames, flag $8000 = mirrored), then frames"}
WORDS_PER_LINE = 8
PIECE = 5                       # Y, size, tile word, X


def _hex(data: bytes) -> str:
    return ",".join(f"${b:02X}" for b in data)


def read_asm(path) -> str:
    """A source file as the assembler reads it, line endings normalised."""
    return read_source(path).replace("\r\n", "\n")


def _signed(value: int) -> str:
    return f"-${256 - value:02X}" if value & 0x80 else f"${value:02X}"


class _Writer:
    def __init__(self, kind, name, rom, start, end, tree, names):
        self.kind, self.name, self.rom = kind, name, rom
        self.start, self.end, self.tree = start, end, tree
        self.names = names
        self.outer = sorted(a for a in names if not start <= a < end)
        self.words = {link.at: link for link in tree.offsets} if tree else {}
        self.nodes = self._nodes()
        self.labels = self._labels()
        self.inner = sorted(self.labels)

    def _nodes(self) -> list[tuple[int, int, int]]:
        """The nodes that own their first byte; one that starts inside an
        earlier node only puts a label there."""
        kept, position = [], self.start
        for at, end, level in (self.tree.spans if self.tree else ()):
            if at >= position and at < self.end:
                kept.append((at, end, level))
                position = end
        return kept

    def _labels(self) -> dict[int, str]:
        labels, count = {self.start: f"{self.name}_base"}, {}
        last = len(self.tree.fact["levels"]) - 1 if self.tree else 0
        for at, _, level in (self.tree.spans if self.tree else ()):
            if at in labels or not self.start <= at < self.end or at - 1 in self.words:
                continue
            stem = LABELS[self.kind][level == last]
            labels[at] = f"{self.name}_{stem}_{count.get(stem, 0):02d}"
            count[stem] = count.get(stem, 0) + 1
        return labels

    def place(self, at: int) -> str:
        own = self.start <= at < self.end
        starts = self.inner if own else self.outer
        index = bisect_right(starts, at) - 1
        if index < 0:
            raise ProjectError(f"{self.name}: an offset leads to {at:06X}, which has no label")
        base = starts[index]
        label = self.labels[base] if own else self.names[base]
        return label if base == at else f"{label}+${at - base:X}"

    def field(self, link) -> str:
        """The directive of one offset word or pointer."""
        return f"dc.l\t{self.place(link.target)}" if link.type == "l" else (
            f"dc.w\t{self.offset(link)}")

    @staticmethod
    def size(link) -> int:
        return 4 if link.type == "l" else 2

    def offset(self, link) -> str:
        base = self.place(link.base)
        text = f"{self.place(link.target)}-{f'({base})' if '+' in base else base}"
        return f"({text})|${link.flags:04X}" if link.flags else text

    # Every line is a row (start, end, text), so a label can go inside it.
    def raw(self, start: int, end: int, note: str) -> list[tuple[int, int, str]]:
        """Bytes outside any node, with the offset words among them."""
        rows, at = [], start
        while at < end:
            link = self.words.get(at)
            if link and at + self.size(link) <= end:
                rows.append((at, at + self.size(link), f"{self.field(link)}\t; {note}"))
                at += self.size(link)
                continue
            stop = min([end, at + 16] + [w for w in self.words if at < w < end])
            rows.append((at, stop, f"dc.b\t{_hex(self.rom[at:stop])}\t; {note}"))
            at = stop
        return rows

    def colour_row(self, start: int, end: int) -> tuple[int, int, str]:
        return start, end, "dc.w\t" + ",".join(
            f"${int.from_bytes(self.rom[a:a + 2], 'big'):04X}" for a in range(start, end, 2))

    def colours(self, start: int, end: int) -> list[tuple[int, int, str]]:
        step = 2 * WORDS_PER_LINE
        return [self.colour_row(at, min(at + step, end)) for at in range(start, end, step)]

    def node(self, at: int, end: int, level: int) -> list[tuple[int, int, str]]:
        spec = self.tree.fact["levels"][level]
        inner = spec.get("offsets") or spec.get("pointers")
        if inner:
            rows, position = [], at + inner.get("header", 0)
            if position > at:
                rows.append((at, position, f"dc.b\t{_hex(self.rom[at:position])}\t; header"))
            index = 0
            while position in self.words and position < end:
                link = self.words[position]
                rows.append((position, position + self.size(link),
                             f"{self.field(link)}\t; ${index:02X}"))
                position, index = position + self.size(link), index + 1
            return rows + self.raw(position, end, "end of the offsets")
        body = at + spec["list"].get("header", 0)
        head = f"dc.b\t{_hex(self.rom[at:min(body, end)])}\t; "
        if self.kind == "palette":
            return ([(at, body, head + "header")] if body > at else []) + self.colours(body, end)
        if end <= body:
            return [(at, end, head + "no pieces")]
        rows = [(at, body, head + "pieces - 1, header")]
        for piece in range(body, end, PIECE):
            y, size, high, low, x = self.rom[piece:piece + PIECE]
            rows.append((piece, piece + PIECE, f"dc.b\t{_signed(y)},${size:02X},${high:02X},"
                         f"${low:02X},{_signed(x)}"
                         + ("\t; Y, size, tile word, X" if piece == body else "")))
        return rows

    def split(self, start: int, end: int, text: str) -> list[tuple[int, int, str]]:
        """A row cut at the labels inside it (never inside an offset word)."""
        cuts = [a for a in self.inner if start < a < end]
        if not cuts:
            return [(start, end, text)]
        words = text.startswith("dc.w") and not any((a - start) % 2 for a in cuts)
        note = "" if words else "\t; shared with the node above"
        return [self.colour_row(a, b) if words else (a, b, f"dc.b\t{_hex(self.rom[a:b])}{note}")
                for a, b in zip([start, *cuts], [*cuts, end])]

    def text(self) -> str:
        if self.tree is None:
            rows = self.colours(self.start, self.end)
        else:
            rows, position = [], self.start
            for at, end, level in self.nodes:
                rows += self.raw(position, at, "not referenced") + self.node(at, end, level)
                position = end
            rows += self.raw(position, self.end, "not referenced")
        lines = [f"; {self.name}: {INTRO[self.kind]}.", f"{self.name}_base:"]
        for row in rows:
            for at, _, text in self.split(*row):
                if at in self.labels and at != self.start:
                    lines.append(f"{self.labels[at]}:")
                lines.append(f"\t\t{text}")
        return "\n".join(lines) + "\n"


def source_text(kind: str, name: str, rom: bytes, start: int, end: int, tree,
                names: dict[int, str]) -> str:
    """The region as source. `tree` is its proven tree fact (None for a plain
    list of colours); `names` are the project's names by address."""
    if kind not in KINDS:
        raise ProjectError(f"{name}: {kind} is not a source kind")
    if kind == "palette" and (end - start) % 2:
        raise ProjectError(f"{name}: a palette has whole words, not {end - start} bytes")
    if kind == "sprites":
        last = tree.fact["levels"][-1]["list"] if tree else {}
        if last.get("record") != PIECE:
            raise ProjectError(f"{name}: sprite attributes need a tree fact whose lists have "
                               f"{PIECE}-byte records")
    return _Writer(kind, name, rom, start, end, tree, names).text()


def _assemble(text: str, path: str, start: int, names: dict[int, str],
              others: dict[str, int] | None, base_dir: str | None = None):
    used = set(IDENTIFIER.findall(text))
    defined = {line.split(":", 1)[0] for line in text.splitlines()
               if ":" in line.split(";", 1)[0] and not line[:1].isspace()}
    known = {**(others or {}), **{name: at for at, name in names.items()}}
    equates = "".join(f"{name}\tequ\t${at:X}\n" for name, at in sorted(known.items())
                      if name in used and name not in defined)
    try:
        return assemble(f"{text}\n{equates}", origin=start, base_dir=base_dir)
    except (AssemblerError, ValueError) as exc:
        raise ProjectError(f"{path}: {exc}") from exc


def source_bytes(text: str, path: str, start: int, names: dict[int, str],
                 others: dict[str, int] | None = None, base_dir: str | None = None,
                 even_words: bool = False) -> bytes:
    """The bytes of one source file assembled on its own at `start`, with the
    project's names at their dump addresses and `others`, labels of other files. `base_dir` is the
    folder of the file, where its character table is looked for. With
    `even_words` a word or long at an odd address is refused: the 68000
    stops with an address error when it reads one."""
    result = _assemble(text, path, start, names, others, base_dir)
    for entry in result.listing if even_words else ():
        if entry.address & 1 and entry.mnemonic in ("dc.w", "dc.l"):
            raise ProjectError(f"{path}: {entry.mnemonic} {entry.operands} falls on an odd address, "
                               f"which the 68000 cannot read; make the text before it one "
                               f"byte longer or shorter")
    return bytes(result.image)


def source_labels(text: str, path: str, start: int, name: str,
                  names: dict[int, str], base_dir: str | None = None) -> dict[str, int]:
    """The labels one source file defines for its region `name`."""
    symbols = _assemble(text, path, start, names, None, base_dir).symbols
    return {label: at for label, at in symbols.items() if label.startswith(f"{name}_")}
