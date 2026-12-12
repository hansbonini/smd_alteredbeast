"""A small, byte-perfect 68000 assembler used as a reference implementation.

Design rules, in priority order:

* Two passes. Sizes are known before values, so forward branches resolve.
* No optimisation, no implicit padding, no relaxation. The source states the
  exact form and the encoder emits exactly those bytes.
* Every value is range-checked at the point of use; nothing is truncated.
* All mutable state is in the result object; no globals and no host dependence.
* `org` changes the location counter without emitting padding. Unfilled gaps
  are an error, because a matching build must account for every byte.

Supported syntax: labels end with a colon (`name equ value` and
`name = value` need none), semicolons start comments, numbers use `$` or `0x`
for hex and `%` for binary, and `*` is the current address. The 68000
encoder lives in `m68k.py`, the Z80 backend in `z80.py` and the macro
preprocessor in `preprocessor.py`.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Callable

from tools.common import ToolError


class AssemblerError(ToolError, ValueError):
    """Any refusal to assemble: syntax, range, duplicate symbol, or gap."""


# ---------------------------------------------------------------------------
# Public result types
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ListingEntry:
    address: int
    length: int
    mnemonic: str
    operands: str
    data: bytes
    line_no: int

    def line(self) -> str:
        raw = " ".join(f"{b:02X}" for b in self.data)
        return f"{self.address:08X}: {raw:<11}  {self.mnemonic:<8} {self.operands}".rstrip()


@dataclass(frozen=True)
class AssemblyResult:
    image: bytes
    symbols: dict[str, int]
    listing: tuple[ListingEntry, ...]
    origin: int

    def hex(self) -> str:
        return self.image.hex().upper()

    def lines(self) -> list[str]:
        return [entry.line() for entry in self.listing]


# ---------------------------------------------------------------------------
# Expression evaluator (integer only, no eval, deterministic)
# ---------------------------------------------------------------------------
_NUM_RE = re.compile(r"^(?:\$[0-9A-Fa-f]+|0[xX][0-9A-Fa-f]+|%[01]+|[0-9]+)$")
_IDENT_RE = re.compile(r"^[A-Za-z_.][A-Za-z0-9_.]*$")


def _tokenize_expr(text: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    index = 0
    while index < len(text):
        char = text[index]
        if char.isspace():
            index += 1
            continue
        if char == "'":
            # 1 to 4 characters packed big-endian ('SEGA'); '' is a quote.
            literal: list[str] = []
            index += 1
            while True:
                if index >= len(text):
                    raise AssemblerError("unterminated character literal")
                if text[index] == "'":
                    if text[index + 1 : index + 2] == "'":
                        literal.append("'")
                        index += 2
                        continue
                    index += 1
                    break
                literal.append(text[index])
                index += 1
            if not 1 <= len(literal) <= 4:
                raise AssemblerError("character literal must hold 1 to 4 characters")
            value = 0
            for item in literal:
                if ord(item) > 0xFF:
                    raise AssemblerError(f"character {item!r} is not a byte")
                value = (value << 8) | ord(item)
            tokens.append(("NUM", str(value)))
            continue
        if char in "+-~()&|^":
            tokens.append(("OP", char))
            index += 1
            continue
        if char in "*/":
            tokens.append(("OP", char))
            index += 1
            continue
        if text.startswith("<<", index) or text.startswith(">>", index):
            tokens.append(("OP", text[index : index + 2]))
            index += 2
            continue
        end = index
        while end < len(text) and not text[end].isspace() and text[end] not in "+-~()&|^*/<>":
            end += 1
        word = text[index:end]
        if not word:
            raise AssemblerError(f"cannot tokenise expression near {text[index:index+8]!r}")
        if _NUM_RE.match(word):
            tokens.append(("NUM", word))
        elif _IDENT_RE.match(word):
            tokens.append(("IDENT", word))
        else:
            raise AssemblerError(f"invalid token {word!r} in expression")
        index = end
    return tokens


def _parse_number(word: str) -> int:
    if word.startswith("$"):
        return int(word[1:], 16)
    if word.lower().startswith("0x"):
        return int(word[2:], 16)
    if word.startswith("%"):
        return int(word[1:], 2)
    return int(word, 10)


class _ExprParser:
    def __init__(self, text: str, symbols: dict[str, int], pc: int) -> None:
        self.tokens = _tokenize_expr(text)
        self.pos = 0
        self.symbols = symbols
        self.pc = pc

    def _peek(self) -> str | None:
        return self.tokens[self.pos][1] if self.pos < len(self.tokens) else None

    def _take(self) -> tuple[str, str]:
        if self.pos >= len(self.tokens):
            raise AssemblerError("unexpected end of expression")
        token = self.tokens[self.pos]
        self.pos += 1
        return token

    def parse(self) -> int:
        value = self._bit_or()
        if self.pos != len(self.tokens):
            raise AssemblerError(f"unexpected token {self.tokens[self.pos][1]!r}")
        return value

    def _binary(
        self, sub: Callable[[], int], operators: dict[str, Callable[[int, int], int]]
    ) -> int:
        value = sub()
        while self._peek() in operators:
            op = self._take()[1]
            right = sub()
            value = operators[op](value, right)
        return value

    def _bit_or(self) -> int:
        return self._binary(self._bit_xor, {"|": lambda a, b: a | b})

    def _bit_xor(self) -> int:
        return self._binary(self._bit_and, {"^": lambda a, b: a ^ b})

    def _bit_and(self) -> int:
        return self._binary(self._shift, {"&": lambda a, b: a & b})

    def _shift(self) -> int:
        def shift_left(a: int, b: int) -> int:
            if not 0 <= b <= 1024:
                _bad_shift(b)
            return a << b

        def shift_right(a: int, b: int) -> int:
            if not 0 <= b <= 1024:
                _bad_shift(b)
            return a >> b

        return self._binary(self._add, {"<<": shift_left, ">>": shift_right})

    def _add(self) -> int:
        return self._binary(self._mul, {"+": lambda a, b: a + b, "-": lambda a, b: a - b})

    def _mul(self) -> int:
        def divide(a: int, b: int) -> int:
            if b == 0:
                raise AssemblerError("division by zero")
            quotient = abs(a) // abs(b)
            return quotient if (a < 0) == (b < 0) else -quotient

        return self._binary(self._unary, {"*": lambda a, b: a * b, "/": divide})

    def _unary(self) -> int:
        op = self._peek()
        if op in ("+", "-", "~"):
            self._take()
            value = self._unary()
            if op == "+":
                return value
            if op == "-":
                return -value
            return ~value
        return self._primary()

    def _primary(self) -> int:
        kind, text = self._take()
        if kind == "NUM":
            return _parse_number(text)
        if kind == "IDENT":
            if text not in self.symbols:
                raise AssemblerError(f"undefined symbol {text!r}")
            return self.symbols[text]
        if text == "*":
            return self.pc
        if text == "(":
            value = self._bit_or()
            closing = self._take()
            if closing[1] != ")":
                raise AssemblerError("expected closing parenthesis")
            return value
        raise AssemblerError(f"unexpected token {text!r}")


def _bad_shift(count: int) -> int:
    raise AssemblerError(f"shift count {count} outside the allowed range 0..1024")


def evaluate(text: str, symbols: dict[str, int], pc: int) -> int:
    """Evaluate an integer expression with explicit symbols and known PC."""
    return _ExprParser(text.strip(), symbols, pc).parse()


# ---------------------------------------------------------------------------
# Statements
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Statement:
    line_no: int
    label: str
    op: str
    operands: str
    text: str


def _split_operands(text: str) -> list[str]:
    """Split on commas outside parentheses and string literals."""
    parts: list[str] = []
    depth = 0
    quote = False
    current: list[str] = []
    for char in text:
        if char == '"':
            quote = not quote
            current.append(char)
        elif char == "(" and not quote:
            depth += 1
            current.append(char)
        elif char == ")" and not quote:
            depth -= 1
            current.append(char)
        elif char == "," and not quote and depth == 0:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    tail = "".join(current).strip()
    if tail or parts:
        parts.append(tail)
    return [part for part in parts if part]


def split_lines(source: str) -> list[str]:
    """Split source text into lines on ``\n`` only (``\r\n`` too).

    ``str.splitlines`` also breaks on ``\x0b``, ``\x0c``, ``\x1c``-``\x1e``
    and ``\x85``, which interactive-disassembler exports carry inside
    comments; a comment must never become a statement.
    """
    lines = source.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


def _parse_source(source: str) -> list[Statement]:
    statements: list[Statement] = []
    for line_no, raw in enumerate(split_lines(source), 1):
        text = raw.split(";", 1)[0].strip()
        if not text:
            continue
        label = ""
        label_match = re.match(r"^([A-Za-z_.][A-Za-z0-9_.]*):\s*(.*)$", text)
        if label_match:
            label = label_match.group(1)
            text = label_match.group(2).strip()
        else:
            equ_match = re.match(
                r"^([A-Za-z_.][A-Za-z0-9_.]*)\s+(?:equ\b|=)\s*(.*)$|^([A-Za-z_.][A-Za-z0-9_.]*)\s*=\s*(.*)$",
                text, re.IGNORECASE)
            if equ_match:
                name = equ_match.group(1) or equ_match.group(3)
                value = equ_match.group(2) if equ_match.group(1) else equ_match.group(4)
                statements.append(Statement(line_no, name, "equ", value.strip(), text))
                continue
        if not text:
            if label:
                statements.append(Statement(line_no, label, "", "", ""))
            continue
        fields = text.split(None, 1)
        op = fields[0].lower()
        operands = fields[1].strip() if len(fields) > 1 else ""
        if op == "=":
            op = "equ"
        if op == "end":
            statements.append(Statement(line_no, label, op, operands, text))
            break
        statements.append(Statement(line_no, label, op, operands, text))
    return statements


# ---------------------------------------------------------------------------
# Instruction encoding (see m68k.py)
# ---------------------------------------------------------------------------
def _be16(value: int) -> bytes:
    return bytes([(value >> 8) & 0xFF, value & 0xFF])


def _be32(value: int) -> bytes:
    return bytes([(value >> 24) & 0xFF, (value >> 16) & 0xFF,
                  (value >> 8) & 0xFF, value & 0xFF])


def _check(value: int, low: int, high: int, what: str) -> int:
    if not (low <= value <= high):
        raise AssemblerError(f"{what} {value} outside the range {low}..{high}")
    return value


def _encode_instruction(
    op: str, operands: list[str], symbols: dict[str, int], pc: int
) -> bytes:
    from .m68k import encode

    return encode(op, operands, symbols, pc)


# ---------------------------------------------------------------------------
# Size computation, pass one
# ---------------------------------------------------------------------------
def _data_items(operands: str) -> list[str]:
    return _split_operands(operands)


def _size_of_instruction(
    op: str, operands: list[str], symbols: dict[str, int], pc: int
) -> int:
    """Instruction length from its written form; values may still be unknown."""
    from .m68k import encode

    return len(encode(op, operands, symbols, pc, sizing=True))


def _string_bytes(item: str):
    item = item.strip()
    if len(item) >= 2 and item[0] == item[-1] and item[0] in "\"'":
        return item[1:-1].encode("latin-1")
    return None


def _align_pad(st: Statement, symbols: dict[str, int], pc: int) -> int:
    """Bytes `align n[,fill]` adds to reach the next multiple of n."""
    items = _data_items(st.operands)
    if not 1 <= len(items) <= 2:
        raise AssemblerError(f"line {st.line_no}: align needs n[,fill]")
    boundary = evaluate(items[0], symbols, pc)
    if boundary < 1:
        raise AssemblerError(f"line {st.line_no}: align boundary must be positive")
    return -pc % boundary


def _incbin_file(
    st: Statement, items: list[str], files: dict[str, bytes] | None,
    symbols: dict[str, int], pc: int,
) -> bytes | None:
    """Bytes of `incbin "name"[,offset[,length]]`, or None when the operands are
    start,length."""
    if not 1 <= len(items) <= 3:
        return None
    name = _string_bytes(items[0])
    if name is None:
        return None
    key = name.decode("latin-1")
    if files is None or key not in files:
        raise AssemblerError(f"line {st.line_no}: incbin file {key!r} not supplied")
    if len(items) == 1:
        return files[key]
    start = evaluate(items[1], symbols, pc)
    length = (evaluate(items[2], symbols, pc) if len(items) == 3
              else len(files[key]) - start)
    if start < 0 or length < 0 or start + length > len(files[key]):
        raise AssemblerError(f"line {st.line_no}: incbin {start},{length} is outside "
                             f"{key!r} ({len(files[key])} bytes)")
    return files[key][start : start + length]


def _size_of(
    st: Statement, symbols: dict[str, int], pc: int,
    files: dict[str, bytes] | None = None,
) -> int:
    op = st.op
    if op in ("", "equ", "org", "end"):
        return 0
    if op == "even":
        return pc & 1
    if op.startswith("dc."):
        unit = {"b": 1, "w": 2, "l": 4}[op[3]]
        total = 0
        for item in _data_items(st.operands):
            text = _string_bytes(item)
            total += len(text) if text is not None else unit
        return total
    if op == "align":
        return _align_pad(st, symbols, pc)
    if op.startswith(("ds.", "dcb.")):
        unit = {"b": 1, "w": 2, "l": 4}[op.split(".")[1]]
        items = _data_items(st.operands)
        if op.startswith("dcb.") and len(items) != 2:
            raise AssemblerError(f"line {st.line_no}: dcb needs count,value")
        count = evaluate(items[0], symbols, pc)
        if count < 0:
            raise AssemblerError(f"line {st.line_no}: negative reservation count")
        return count * unit
    if op == "incbin":
        items = _data_items(st.operands)
        blob = _incbin_file(st, items, files, symbols, pc)
        if blob is not None:
            return len(blob)
        if len(items) != 2:
            raise AssemblerError(f"line {st.line_no}: incbin needs start,length")
        return evaluate(items[1], symbols, pc)
    return _size_of_instruction(op, _data_items(st.operands), symbols, pc)


# ---------------------------------------------------------------------------
# Byte emission, pass two
# ---------------------------------------------------------------------------
def _emit(
    st: Statement, symbols: dict[str, int], pc: int, rom: bytes, fill: int,
    files: dict[str, bytes] | None = None,
) -> bytes:
    op = st.op
    if op in ("", "equ", "org", "end"):
        return b""
    if op == "even":
        if not pc & 1:
            return b""
        items = _data_items(st.operands)
        value = evaluate(items[0], symbols, pc) if items else fill
        _check(value, 0, 255, "fill byte")
        return bytes([value & 0xFF])
    if op.startswith("dc."):
        unit = {"b": 1, "w": 2, "l": 4}[op[3]]
        out = bytearray()
        for item in _data_items(st.operands):
            text = _string_bytes(item)
            if text is not None:
                out.extend(text)
                continue
            value = evaluate(item, symbols, pc + len(out))
            if unit == 1:
                _check(value, -128, 255, "byte value")
                out.append(value & 0xFF)
            elif unit == 2:
                _check(value, -32768, 65535, "word value")
                out.extend(_be16(value & 0xFFFF))
            else:
                _check(value, -(1 << 31), (1 << 32) - 1, "long value")
                out.extend(_be32(value & 0xFFFFFFFF))
        return bytes(out)
    if op == "align":
        count = _align_pad(st, symbols, pc)
        items = _data_items(st.operands)
        value = evaluate(items[1], symbols, pc) if len(items) > 1 else fill
        _check(value, 0, 255, "fill byte")
        return bytes([value & 0xFF]) * count
    if op.startswith(("ds.", "dcb.")):
        unit = {"b": 1, "w": 2, "l": 4}[op.split(".")[1]]
        items = _data_items(st.operands)
        count = evaluate(items[0], symbols, pc)
        value = evaluate(items[1], symbols, pc) if len(items) > 1 else fill
        if unit == 1:
            _check(value, 0, 255, "fill byte")
            return bytes([value & 0xFF]) * count
        if unit == 2:
            _check(value, 0, 0xFFFF, "fill word")
            return _be16(value & 0xFFFF) * count
        _check(value, 0, 0xFFFFFFFF, "fill long")
        return _be32(value & 0xFFFFFFFF) * count
    if op == "incbin":
        items = _data_items(st.operands)
        blob = _incbin_file(st, items, files, symbols, pc)
        if blob is not None:
            return bytes(blob)
        if len(items) != 2:
            raise AssemblerError(f"line {st.line_no}: incbin needs start,length")
        start = evaluate(items[0], symbols, pc)
        length = evaluate(items[1], symbols, pc)
        if start < 0 or length < 0 or start + length > len(rom):
            raise AssemblerError(f"line {st.line_no}: incbin outside the supplied image")
        return rom[start : start + length]
    return _encode_instruction(op, _data_items(st.operands), symbols, pc)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------
def assemble(
    source: str,
    *,
    rom: bytes = b"",
    origin: int = 0,
    fill: int = 0xFF,
    cpu: str = "m68k",
    preprocess: bool = True,
    base_dir: str | None = None,
    files: dict[str, bytes] | None = None,
) -> AssemblyResult:
    """Assemble source into a flat, byte-exact image.

    `rom` supplies the bytes used by `incbin`. `origin` is the initial location
    counter. `fill` is the explicit pad value used by `even`, `ds`, and `incbin`
    gaps; it is never applied automatically. The macro preprocessor runs first
    unless `preprocess` is false; `files` maps names to bytes for the quoted form
    `incbin "name"[,offset[,length]]`; `base_dir` anchors relative `include` paths.
    """
    _check(fill, 0, 255, "fill byte")
    if preprocess:
        from .preprocessor import preprocess as _pp

        source = _pp(source, base_dir=base_dir, cpu=cpu)
    if cpu.lower() in ("z80", "z"):
        from .z80 import assemble_z80

        return assemble_z80(source, rom=rom, origin=origin, fill=fill)
    if cpu.lower() not in ("m68k", "68000", "68k"):
        raise AssemblerError(f"unknown cpu {cpu!r}")
    statements = _parse_source(source)
    current: Statement | None = None
    try:
        # Pass one: collect symbols and sizes. `org` changes the counter.
        symbols: dict[str, int] = {}
        pc = origin
        for st in statements:
            current = st
            if st.op == "org":
                pc = evaluate(st.operands, symbols, pc)
                if st.label:
                    if st.label in symbols:
                        raise AssemblerError(f"line {st.line_no}: duplicate label {st.label!r}")
                    symbols[st.label] = pc
                continue
            if st.label:
                if st.label in symbols:
                    raise AssemblerError(f"line {st.line_no}: duplicate label {st.label!r}")
                symbols[st.label] = pc
            if st.op == "equ":
                if not st.label:
                    raise AssemblerError(f"line {st.line_no}: equ requires a label")
                symbols[st.label] = evaluate(st.operands, symbols, pc)
                continue
            pc += _size_of(st, symbols, pc, files)

        # Pass two: emit bytes, checking that every address was supplied.
        image = bytearray()
        pc = origin
        listing: list[ListingEntry] = []
        for st in statements:
            current = st
            if st.op == "org":
                pc = evaluate(st.operands, symbols, pc)
                continue
            if st.op == "equ" or st.op == "end":
                continue
            if pc != origin + len(image):
                raise AssemblerError(
                    f"line {st.line_no}: unfilled gap 0x{origin + len(image):X}..0x{pc:X}; "
                    "use ds or incbin to supply every byte"
                )
            data = _emit(st, symbols, pc, rom, fill, files)
            if data:
                image.extend(data)
                listing.append(
                    ListingEntry(pc, len(data), st.op, st.operands, data, st.line_no)
                )
                pc += len(data)
    except AssemblerError as exc:
        if current is None or str(exc).startswith("line "):
            raise
        raise AssemblerError(f"line {current.line_no}: {exc}") from None

    return AssemblyResult(bytes(image), symbols, tuple(listing), origin)
