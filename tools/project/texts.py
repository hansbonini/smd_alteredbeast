"""Texts as assembler source, through a character table.

A ``text`` asset is a file main.asm includes, like a palette: `text_source`
writes it from the region's bytes with the armips directives the assembler
knows (``.loadtable``, ``.string``, ``.stringn``). Options of the asset:

* ``table``: the character table (.tbl), from the project root. It is written
  by hand, unlike the texts;
* ``layout``: the steps one entry is made of, repeated to the end of the region
  (default: one ``text``):

  - ``b``, ``w``, ``l``: a number, with an optional name (``vdp:l``);
  - ``text``: characters up to and including an end byte;
  - ``text:16``: exactly that many bytes of characters;
  - ``count``: a word, the characters of the next ``text`` less one;
  - ``size``: two words, the columns and rows of the next ``text`` less one;
  - ``offsets:5``: that many words, offsets from the region to its texts;
  - ``pointers:3``: that many longs, addresses of its texts (like offsets,
    only once, before the first entry);
  - ``bytes``, ``bytes:4``: bytes as they are, to the end of the region or a number;

* ``ends``: the bytes that end a ``text`` (default: the table's terminator;
  an empty list when nothing but the next label does);
* ``stop``: hex bytes that end the list of entries; bytes after them are raw;
* ``row``: true to write each entry on one line, for numbers and sized texts.

Counts and offsets are label differences, so a text may grow. A region whose
texts all have a fixed size has to keep its size: `fixed_size` tells. A zero
byte that only pads a text to an even address becomes ``even``.
"""

from __future__ import annotations

import re

from tools.common.charset import Charset

from .errors import ProjectError

OPTIONS = {"table": str, "layout": list, "ends": list, "stop": str, "row": bool}
WIDTH = {"b": 1, "w": 2, "l": 4}
STEP = re.compile(r"(?:(?P<name>[a-z_]+):)?(?P<number>[bwl])$|(?P<word>text|bytes)(?::(?P<size>\d+))?$"
                  r"|(?P<plain>count|size)$|(?P<links>offsets|pointers):(?P<entries>\d+)$")


def check_options(options: dict) -> None:
    for key, value in options.items():
        if key not in OPTIONS:
            raise ProjectError(f"unknown option {key!r}; a text takes {', '.join(OPTIONS)}")
        if type(value) is not OPTIONS[key]:
            raise ProjectError(f"option {key} must be {OPTIONS[key].__name__}")
    if "table" not in options:
        raise ProjectError("a text needs the option table (its .tbl file)")
    for step in options.get("layout", []):
        if not isinstance(step, str) or not STEP.match(step):
            raise ProjectError(f"{step!r} is not a step of a text layout")
    if not options.get("layout", ["text"]):
        raise ProjectError("the layout has no steps")
    if not all(type(byte) is int and 0 <= byte <= 255 for byte in options.get("ends", [])):
        raise ProjectError("ends lists bytes")
    if options.get("row") and not all(STEP.match(step)["number"] or re.match(r"text:", step)
                                      for step in options.get("layout", ["text"])):
        raise ProjectError("a row is made of numbers and texts of a size")
    try:
        bytes.fromhex(options.get("stop", ""))
    except ValueError:
        raise ProjectError("stop is a run of hex bytes") from None


def fixed_size(options: dict) -> bool:
    """Whether no text of the region can change its length."""
    layout = options.get("layout", ["text"])
    return "count" not in layout and (layout.count("text") <= layout.count("size"))


def _hex(data: bytes) -> list[str]:
    return [f"${byte:02X}" for byte in data]


class _Writer:
    def __init__(self, name, data, start, options, charset, names):
        self.name, self.data, self.start = name, data, start
        self.charset, self.names = charset, names
        self.steps = [STEP.match(step) for step in options.get("layout", ["text"])]
        self.ends = set(options.get("ends", charset.terminator[:1]))
        self.stop = bytes.fromhex(options.get("stop", ""))
        self.row = options.get("row", False)
        self.fields = ", ".join(options.get("layout", [])) if self.row else ""
        self.labels: dict[int, str] = {}
        self.rows: list[tuple[int, str]] = []
        self.end = len(data)
        self.linked = False             # offsets and pointers are read once

    def fail(self, at: int, what: str):
        raise ProjectError(f"{self.name}: {what} at {self.start + at:06X}; the layout does not fit")

    def take(self, at: int, size: int) -> bytes:
        if at + size > self.end:
            self.fail(at, f"{size} bytes do not fit before the end")
        return self.data[at:at + size]

    def place(self, at: int) -> None:
        """Give the offset `at` a label."""
        self.labels.setdefault(at, "")

    def pads(self, at: int) -> bool:
        """Whether the byte at `at` only makes what follows start at an even address."""
        return (at > 0 and self.data[at] == 0 and (self.start + at) % 2 == 1
                and (at + 1 == self.end or at + 1 in self.labels))

    def links(self, at: int, kind: str, count: int) -> int:
        size = 2 if kind == "offsets" else 4
        for index in range(count):
            value = int.from_bytes(self.take(at, size), "big")
            target = value if kind == "offsets" else value - self.start
            if 0 <= target < self.end:
                self.place(target)
                self.rows.append((at, (kind, target, index)))
            elif kind == "pointers":
                label = self.names.get(value, f"${value:08X}")
                self.rows.append((at, f"dc.l\t{label}\t; ${index:02X}"))
            else:
                self.fail(at, f"the offset ${value:04X} leaves the region")
            at += size
        return at

    def arguments(self, chunk: bytes) -> list[list[str]]:
        """The chunk as directive arguments, one list a source line: a line ends
        after the control codes (entries in braces) that follow a text."""
        lines, args, text, at = [], [], "", 0
        printed = code = False

        def flush():
            nonlocal text
            if text:
                args.append('"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"')
                text = ""

        for entry, size in self.charset.decode(chunk):
            control = entry is not None and entry.startswith("{")
            if code and printed and not control:
                flush()
                lines.append(args)
                args, printed = [], False
            if entry is None:
                flush()
                args += _hex(chunk[at:at + size])
            else:
                text += entry
            code, printed = control, printed or not control
            at += size
        flush()
        return [*lines, args] if args or not lines else lines

    def strings(self, at: int, chunk: bytes, lead: list[str], note: str = "") -> None:
        end = b"" if note else self.charset.terminator
        word = ".stringn"
        body = chunk
        if end and chunk.endswith(end):
            word, body = ".string", chunk[:-len(end)]
        lines = self.arguments(body) if body else [[]]
        if not body:
            lines = [['""']]
        lines[0] = lead + lines[0]
        for index, args in enumerate(lines):
            last = index == len(lines) - 1
            self.rows.append((at if index == 0 else -1,
                              f"{word if last else '.stringn'}\t{','.join(args)}"
                              + (f"\t; {note}" if note and last else "")))

    def text_end(self, at: int) -> int:
        """Where the text that starts at `at` ends: after an end byte, at the next
        label, or at the end of the region."""
        stop = min([label for label in self.labels if label > at], default=self.end)
        for position in range(at, stop):
            if self.data[position] in self.ends:
                return position + 1
        return stop - 1 if stop - 1 > at and self.data[stop - 2] and self.pads(stop - 1) else stop

    def entry(self, at: int) -> int:
        """One pass over the steps; the offset after it."""
        numbers: list[tuple[str, int]] = []         # bytes waiting for a text's line
        first, waiting = at, None                   # waiting: the sizes of the next text
        counted = None                              # the row of its count

        def flush():
            nonlocal numbers
            if numbers:
                self.rows.append((first, "dc.b\t" + ",".join(f"${v:02X}" for _, v in numbers)))
                numbers = []

        for step in self.steps:
            if at >= self.end:
                break
            if step["number"]:
                width = WIDTH[step["number"]]
                chunk = self.take(at, width)
                if width == 1:
                    if not numbers:
                        first = at
                    numbers += [("", byte) for byte in chunk]
                else:
                    flush()
                    note = f"\t; {step['name']}" if step["name"] else ""
                    self.rows.append((at, f"dc.{step['number']}\t${chunk.hex().upper()}{note}"))
                at += width
            elif step["plain"]:
                flush()
                if step["plain"] == "size":
                    columns, rows = (int.from_bytes(self.take(at + i, 2), "big") for i in (0, 2))
                    self.rows.append((at, f"dc.w\t{columns},{rows}\t; columns - 1, rows - 1"))
                    waiting, at = [columns + 1] * (rows + 1), at + 4
                else:
                    size = int.from_bytes(self.take(at, 2), "big") + 1
                    counted = len(self.rows)            # written when its text is placed
                    self.rows.append((at, ""))
                    waiting, at = [size], at + 2
            elif step["links"]:
                if self.linked:
                    continue
                self.linked = True
                flush()
                at = self.links(at, step["links"], int(step["entries"]))
            elif step["word"] == "bytes":
                flush()
                at = self.raw(at, at + int(step["size"]) if step["size"] else self.end)
            else:
                size = step["size"]
                if counted is not None:
                    self.place(at)
                    self.place(at + waiting[0])
                    self.rows[counted] = self.rows[counted][0], ("count", at, at + waiting[0])
                    counted = None
                for length in waiting or [int(size) if size else None]:
                    end = self.text_end(at) if length is None else at + length
                    chunk = self.take(at, end - at)
                    self.strings(first if numbers else at, chunk,
                                 [f"${v:02X}" for _, v in numbers],
                                 f"{length} bytes" if size else "")
                    numbers, at = [], end
                waiting = None
        flush()
        return at

    def line(self, at: int) -> int:
        """One entry on one line: its numbers as bytes, its texts as characters."""
        first, args = at, []
        for step in self.steps:
            if step["number"]:
                args += _hex(self.take(at, WIDTH[step["number"]]))
                at += WIDTH[step["number"]]
            else:
                end = at + int(step["size"])
                args += sum(self.arguments(self.take(at, end - at)), [])
                at = end
        self.rows.append((first, f".stringn\t{','.join(args)}"))
        return at

    def raw(self, at: int, end: int) -> int:
        self.take(at, end - at)
        for line in range(at, end, 16):
            self.rows.append((line, "dc.b\t" + ",".join(_hex(self.data[line:min(line + 16, end)]))))
        return end

    def text(self, table: str) -> str:
        at = 0
        while at < self.end:
            if self.stop and self.data[at:].startswith(self.stop):
                self.rows.append((at, f"dc.b\t{','.join(_hex(self.stop))}\t; the end"))
                at = self.raw(at + len(self.stop), self.end)
                break
            if self.pads(at):
                self.rows.append((at, "even\t0"))
                at += 1
                continue
            before, at = at, self.line(at) if self.row else self.entry(at)
            if at == before:
                self.fail(at, "an entry holds no bytes")
        for index, place in enumerate(sorted(self.labels)):
            self.labels[place] = f"{self.name}_text_{index:02d}"
        base = f"{self.name}_base"
        lines = [f"; {self.name}: text in the characters of {table.rsplit('/', 1)[-1]}.",
                 f'\t\t.loadtable "{table}"', f"{base}:"]
        if self.fields:
            lines.append(f"\t\t; {self.fields}")
        pending = dict(self.labels)
        for place, row in self.rows:
            if place in pending:
                lines.append(f"{pending.pop(place)}:")
            if isinstance(row, tuple):
                kind, first, second = row
                row = (f"dc.w\t{self.labels[second]}-{self.labels[first]}-1\t; characters - 1"
                       if kind == "count" else
                       f"dc.w\t{self.labels[first]}-{base}\t; ${second:02X}" if kind == "offsets"
                       else f"dc.l\t{self.labels[first]}\t; ${second:02X}")
            lines.append(f"\t\t{row}")
        if self.end in pending:
            lines.append(f"{pending.pop(self.end)}:")
        if pending:
            self.fail(min(pending), "a text starts inside another one")
        return "\n".join(lines) + "\n"


def text_source(name: str, data: bytes, start: int, options: dict, charset: Charset,
                table: str, names: dict[int, str]) -> str:
    """The region's source. `table` is the path of its .tbl as the file writes it."""
    return _Writer(name, data, start, options, charset, names).text(table)
