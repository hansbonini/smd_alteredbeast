"""Z80 assembler backend (reference, byte-exact).

Covers the full documented Z80 instruction set plus the undocumented forms
sound drivers use (`ixh/ixl/iyh/iyl`, `sll`, `in f,(c)`, `out (c),0` and the
`DD/FD CB` register-copy forms). Labels and expressions are accepted in every
operand position.

Rules shared with the 68000 backend:

* Two passes. Every Z80 form has a fixed length, so pass one measures a
  statement by encoding it with unknown symbols treated as zero; pass two
  encodes it for real. The two lengths can never disagree.
* No optimisation and no implicit padding. `org` moves the counter; an
  unfilled gap is an error.
* Every value is range-checked where it is used.

Numbers: `$1F`, `0x1F`, `1Fh`, `%101`, `101b`, decimal, `'A'`. A lone `$` is
the current address (`jr $`). `*` is also accepted.
"""

from __future__ import annotations

import re

from .assembler import (AssemblerError, split_lines, AssemblyResult, ListingEntry,
                        _split_operands, _string_bytes, evaluate)

R8 = {"b": 0, "c": 1, "d": 2, "e": 3, "h": 4, "l": 5, "a": 7}
R16 = {"bc": 0, "de": 1, "hl": 2, "sp": 3}
R16_STACK = {"bc": 0, "de": 1, "hl": 2, "af": 3}
INDEX = {"ix": 0xDD, "iy": 0xFD}
HALVES = {"ixh": (0xDD, 4), "ixl": (0xDD, 5), "iyh": (0xFD, 4), "iyl": (0xFD, 5)}
CONDITIONS = {"nz": 0, "z": 1, "nc": 2, "c": 3, "po": 4, "pe": 5, "p": 6, "m": 7}
ALU = {"add": 0, "adc": 1, "sub": 2, "sbc": 3, "and": 4, "xor": 5, "or": 6, "cp": 7}
ROTATE = {"rlc": 0, "rrc": 1, "rl": 2, "rr": 3, "sla": 4, "sra": 5, "sll": 6,
          "sl1": 6, "srl": 7}
BIT_OPS = {"bit": 0x40, "res": 0x80, "set": 0xC0}
NO_OPERAND = {
    "nop": b"\x00", "halt": b"\x76", "di": b"\xF3", "ei": b"\xFB",
    "exx": b"\xD9", "daa": b"\x27", "cpl": b"\x2F", "ccf": b"\x3F",
    "scf": b"\x37", "rlca": b"\x07", "rrca": b"\x0F", "rla": b"\x17",
    "rra": b"\x1F", "neg": b"\xED\x44", "reti": b"\xED\x4D",
    "retn": b"\xED\x45", "rld": b"\xED\x6F", "rrd": b"\xED\x67",
    "ldi": b"\xED\xA0", "ldir": b"\xED\xB0", "ldd": b"\xED\xA8",
    "lddr": b"\xED\xB8", "cpi": b"\xED\xA1", "cpir": b"\xED\xB1",
    "cpd": b"\xED\xA9", "cpdr": b"\xED\xB9", "ini": b"\xED\xA2",
    "inir": b"\xED\xB2", "ind": b"\xED\xAA", "indr": b"\xED\xBA",
    "outi": b"\xED\xA3", "otir": b"\xED\xB3", "outd": b"\xED\xAB",
    "otdr": b"\xED\xBB",
}
DIRECTIVES = {"org", "equ", "end", "db", "defb", "dm", "defm", "dw", "defw",
              "ds", "defs", "incbin", ""}


# ---------------------------------------------------------------------------
# Expressions
# ---------------------------------------------------------------------------
_HEX_SUFFIX = re.compile(r"(?<![\w$%])([0-9][0-9A-Fa-f]*)[hH](?!\w)")
_BIN_SUFFIX = re.compile(r"(?<![\w$%])([01]+)[bB](?!\w)")
_LONE_DOLLAR = re.compile(r"\$(?![0-9A-Fa-f])")


def z80_expression(text: str) -> str:
    """Rewrite Z80 number spellings into the shared evaluator's syntax."""
    out, quoted = [], text.split("'")
    for index, piece in enumerate(quoted):
        if index % 2 == 0:
            piece = _HEX_SUFFIX.sub(r"$\1", piece)
            piece = _BIN_SUFFIX.sub(r"%\1", piece)
            piece = _LONE_DOLLAR.sub("*", piece)
        out.append(piece)
    return "'".join(out)


class _Context:
    def __init__(self, symbols, pc, sizing):
        self.symbols = symbols
        self.pc = pc
        self.sizing = sizing

    def value(self, text):
        try:
            return evaluate(z80_expression(text), self.symbols, self.pc)
        except AssemblerError as exc:
            if self.sizing and "undefined symbol" in str(exc):
                return 0
            raise

    def check(self, value, low, high, what):
        if not self.sizing and not low <= value <= high:
            raise AssemblerError(f"{what} {value} outside the range {low}..{high}")
        return value

    def n8(self, text):
        return self.check(self.value(text), -128, 255, "byte value") & 0xFF

    def n16(self, text):
        return self.check(self.value(text), -32768, 65535, "word value") & 0xFFFF

    def d8(self, text):
        return self.check(self.value(text), -128, 127, "index displacement") & 0xFF

    def rel(self, text, length=2):
        delta = self.value(text) - (self.pc + length)
        return self.check(delta, -128, 127, "relative jump") & 0xFF


# ---------------------------------------------------------------------------
# Operands
# ---------------------------------------------------------------------------
def _wrapped(text):
    """True when the whole operand is one parenthesised group."""
    if not (text.startswith("(") and text.endswith(")")):
        return False
    depth = 0
    for index, char in enumerate(text):
        depth += char == "("
        depth -= char == ")"
        if depth == 0 and index != len(text) - 1:
            return False
    return True


def operand(text):
    """Classify one operand: (kind, detail...)."""
    t = text.strip()
    low = t.lower().replace(" ", "")
    if low in R8:
        return ("r", R8[low])
    if low in HALVES:
        return ("half",) + HALVES[low]
    if low in ("bc", "de", "hl", "sp", "af", "ix", "iy", "i", "r"):
        return ("reg", low)
    if low == "af'":
        return ("reg", "af'")
    if _wrapped(t):
        inner = t[1:-1].strip()
        inner_low = low[1:-1]
        if inner_low in ("hl", "bc", "de", "sp", "c"):
            return ("ind", inner_low)
        if inner_low in ("ix", "iy"):
            return ("idx", INDEX[inner_low], "0")
        match = re.match(r"^(ix|iy)\s*([+-].*)$", inner, re.IGNORECASE)
        if match:
            return ("idx", INDEX[match.group(1).lower()], match.group(2))
        return ("mem", inner)
    return ("imm", t)


# ---------------------------------------------------------------------------
# Encoder
# ---------------------------------------------------------------------------
def _le16(value):
    return bytes((value & 0xFF, (value >> 8) & 0xFF))


def _need(ops, count, op):
    if len(ops) != count:
        raise AssemblerError(f"{op!r} expects {count} operand(s), got {len(ops)}")


def _bad(op, ops):
    return AssemblerError(f"unsupported operands for {op!r}: {', '.join(ops)}")


def _r8_operand(o):
    """(prefix, register field) for r, (hl), ixh..; None otherwise."""
    if o[0] == "r":
        return (None, o[1])
    if o[0] == "ind" and o[1] == "hl":
        return (None, 6)
    if o[0] == "half":
        return (o[1], o[2])
    return None


def _encode_ld(c, ops, op):
    _need(ops, 2, op)
    dst, src = operand(ops[0]), operand(ops[1])
    d8, s8 = _r8_operand(dst), _r8_operand(src)
    # 8-bit register / (hl) / index halves
    if d8 and s8:
        if d8[1] == 6 and s8[1] == 6:
            raise _bad(op, ops)              # ld (hl),(hl) is halt
        prefix = d8[0] or s8[0]
        if d8[0] and s8[0] and d8[0] != s8[0]:
            raise _bad(op, ops)
        if prefix and (d8[1] == 6 or s8[1] == 6 or
                       (dst[0] == "r" and dst[1] in (4, 5)) or
                       (src[0] == "r" and src[1] in (4, 5))):
            raise _bad(op, ops)              # h/l cannot mix with index halves
        return bytes(([prefix] if prefix else []) + [0x40 | d8[1] << 3 | s8[1]])
    if d8 and src[0] == "imm":
        return bytes(([d8[0]] if d8[0] else []) + [0x06 | d8[1] << 3, c.n8(src[1])])
    if dst[0] == "r" and src[0] == "idx":
        return bytes([src[1], 0x46 | dst[1] << 3, c.d8(src[2])])
    if dst[0] == "idx" and src[0] == "r":
        return bytes([dst[1], 0x70 | src[1], c.d8(dst[2])])
    if dst[0] == "idx" and src[0] == "imm":
        return bytes([dst[1], 0x36, c.d8(dst[2]), c.n8(src[1])])
    if dst == ("r", 7):
        if src == ("ind", "bc"):
            return b"\x0A"
        if src == ("ind", "de"):
            return b"\x1A"
        if src[0] == "mem":
            return b"\x3A" + _le16(c.n16(src[1]))
        if src == ("reg", "i"):
            return b"\xED\x57"
        if src == ("reg", "r"):
            return b"\xED\x5F"
    if src == ("r", 7):
        if dst == ("ind", "bc"):
            return b"\x02"
        if dst == ("ind", "de"):
            return b"\x12"
        if dst[0] == "mem":
            return b"\x32" + _le16(c.n16(dst[1]))
        if dst == ("reg", "i"):
            return b"\xED\x47"
        if dst == ("reg", "r"):
            return b"\xED\x4F"
    # 16-bit
    if dst[0] == "reg" and dst[1] in R16 and src[0] == "imm":
        return bytes([0x01 | R16[dst[1]] << 4]) + _le16(c.n16(src[1]))
    if dst[0] == "reg" and dst[1] in INDEX and src[0] == "imm":
        return bytes([INDEX[dst[1]], 0x21]) + _le16(c.n16(src[1]))
    if dst[0] == "reg" and src[0] == "mem":
        if dst[1] == "hl":
            return b"\x2A" + _le16(c.n16(src[1]))
        if dst[1] in INDEX:
            return bytes([INDEX[dst[1]], 0x2A]) + _le16(c.n16(src[1]))
        if dst[1] in R16:
            return bytes([0xED, 0x4B | R16[dst[1]] << 4]) + _le16(c.n16(src[1]))
    if dst[0] == "mem" and src[0] == "reg":
        if src[1] == "hl":
            return b"\x22" + _le16(c.n16(dst[1]))
        if src[1] in INDEX:
            return bytes([INDEX[src[1]], 0x22]) + _le16(c.n16(dst[1]))
        if src[1] in R16:
            return bytes([0xED, 0x43 | R16[src[1]] << 4]) + _le16(c.n16(dst[1]))
    if dst == ("reg", "sp") and src[0] == "reg":
        if src[1] == "hl":
            return b"\xF9"
        if src[1] in INDEX:
            return bytes([INDEX[src[1]], 0xF9])
    raise _bad(op, ops)


def _encode_alu(c, ops, op):
    code = ALU[op]
    if len(ops) == 2:
        first = operand(ops[0])
        if first[0] == "reg" and first[1] in ("hl", "ix", "iy"):
            return _encode_add16(c, ops, op)
        if first != ("r", 7):
            raise _bad(op, ops)
        ops = ops[1:]
    _need(ops, 1, op)
    src = operand(ops[0])
    reg = _r8_operand(src)
    if reg:
        return bytes(([reg[0]] if reg[0] else []) + [0x80 | code << 3 | reg[1]])
    if src[0] == "idx":
        return bytes([src[1], 0x86 | code << 3, c.d8(src[2])])
    if src[0] == "imm":
        return bytes([0xC6 | code << 3, c.n8(src[1])])
    raise _bad(op, ops)


def _encode_add16(c, ops, op):
    dst, src = operand(ops[0]), operand(ops[1])
    if src[0] != "reg":
        raise _bad(op, ops)
    if dst == ("reg", "hl"):
        if src[1] not in R16:
            raise _bad(op, ops)
        rr = R16[src[1]] << 4
        if op == "add":
            return bytes([0x09 | rr])
        if op == "adc":
            return bytes([0xED, 0x4A | rr])
        if op == "sbc":
            return bytes([0xED, 0x42 | rr])
    if dst[0] == "reg" and dst[1] in INDEX and op == "add":
        table = {"bc": 0, "de": 1, dst[1]: 2, "sp": 3}
        if src[1] not in table:
            raise _bad(op, ops)
        return bytes([INDEX[dst[1]], 0x09 | table[src[1]] << 4])
    raise _bad(op, ops)


def _encode_incdec(c, ops, op):
    _need(ops, 1, op)
    o = operand(ops[0])
    dec = op == "dec"
    reg = _r8_operand(o)
    if reg:
        return bytes(([reg[0]] if reg[0] else []) + [(0x05 if dec else 0x04) | reg[1] << 3])
    if o[0] == "idx":
        return bytes([o[1], 0x35 if dec else 0x34, c.d8(o[2])])
    if o[0] == "reg" and o[1] in R16:
        return bytes([(0x0B if dec else 0x03) | R16[o[1]] << 4])
    if o[0] == "reg" and o[1] in INDEX:
        return bytes([INDEX[o[1]], 0x2B if dec else 0x23])
    raise _bad(op, ops)


def _encode_cb(c, ops, op):
    if op in ROTATE:
        base, args = ROTATE[op] << 3, ops
    else:
        _need(ops[:1], 1, op)
        bit = c.check(c.value(ops[0]), 0, 7, "bit number")
        base, args = BIT_OPS[op] | (bit & 7) << 3, ops[1:]
    if not args or len(args) > 2:
        raise _bad(op, ops)
    target = operand(args[0])
    if len(args) == 2:                     # undocumented (ix+d),r copy form
        copy = operand(args[1])
        if target[0] != "idx" or copy[0] != "r" or op == "bit":
            raise _bad(op, ops)
        return bytes([target[1], 0xCB, c.d8(target[2]), base | copy[1]])
    if target[0] == "idx":
        return bytes([target[1], 0xCB, c.d8(target[2]), base | 6])
    reg = _r8_operand(target)
    if reg and reg[0] is None:
        return bytes([0xCB, base | reg[1]])
    raise _bad(op, ops)


def _encode_jump(c, ops, op):
    if op == "jp" and len(ops) == 1:
        target = operand(ops[0])
        if target in (("ind", "hl"), ("reg", "hl")):
            return b"\xE9"
        if target[0] == "idx" and target[2] == "0" or \
                target[0] == "reg" and target[1] in INDEX:
            return bytes([target[1] if target[0] == "idx" else INDEX[target[1]], 0xE9])
    if op in ("jp", "call"):
        if len(ops) == 2:
            cond = ops[0].strip().lower()
            if cond not in CONDITIONS:
                raise _bad(op, ops)
            base = 0xC2 if op == "jp" else 0xC4
            return bytes([base | CONDITIONS[cond] << 3]) + _le16(c.n16(ops[1]))
        _need(ops, 1, op)
        return bytes([0xC3 if op == "jp" else 0xCD]) + _le16(c.n16(ops[0]))
    if op == "jr":
        if len(ops) == 2:
            cond = ops[0].strip().lower()
            if cond not in ("nz", "z", "nc", "c"):
                raise _bad(op, ops)
            return bytes([0x20 | CONDITIONS[cond] << 3, c.rel(ops[1])])
        _need(ops, 1, op)
        return bytes([0x18, c.rel(ops[0])])
    if op == "djnz":
        _need(ops, 1, op)
        return bytes([0x10, c.rel(ops[0])])
    if op == "ret":
        if not ops:
            return b"\xC9"
        cond = ops[0].strip().lower()
        if len(ops) != 1 or cond not in CONDITIONS:
            raise _bad(op, ops)
        return bytes([0xC0 | CONDITIONS[cond] << 3])
    if op == "rst":
        _need(ops, 1, op)
        vector = c.value(ops[0])
        if not c.sizing and vector not in range(0, 0x40, 8):
            raise AssemblerError(f"rst vector {vector:#x} is not 0..38h in steps of 8")
        return bytes([0xC7 | (vector & 0x38)])
    raise _bad(op, ops)


def _encode_stack(c, ops, op):
    _need(ops, 1, op)
    o = operand(ops[0])
    base = 0xC5 if op == "push" else 0xC1
    if o[0] == "reg" and o[1] in R16_STACK:
        return bytes([base | R16_STACK[o[1]] << 4])
    if o[0] == "reg" and o[1] in INDEX:
        return bytes([INDEX[o[1]], base | 0x20])
    raise _bad(op, ops)


def _encode_ex(c, ops, op):
    _need(ops, 2, op)
    pair = (operand(ops[0]), operand(ops[1]))
    if pair == (("reg", "de"), ("reg", "hl")):
        return b"\xEB"
    if pair == (("reg", "af"), ("reg", "af'")):
        return b"\x08"
    if pair[0] == ("ind", "sp") and pair[1][0] == "reg":
        if pair[1][1] == "hl":
            return b"\xE3"
        if pair[1][1] in INDEX:
            return bytes([INDEX[pair[1][1]], 0xE3])
    raise _bad(op, ops)


def _encode_im(c, ops, op):
    _need(ops, 1, op)
    mode = c.value(ops[0])
    if not c.sizing and mode not in (0, 1, 2):
        raise AssemblerError(f"im mode {mode} is not 0, 1 or 2")
    return bytes([0xED, {0: 0x46, 1: 0x56, 2: 0x5E}.get(mode, 0x46)])


def _encode_io(c, ops, op):
    if op == "in":
        if len(ops) == 1 and operand(ops[0]) == ("ind", "c"):
            return b"\xED\x70"
        _need(ops, 2, op)
        dst, port = operand(ops[0]), operand(ops[1])
        if port == ("ind", "c"):
            if dst[0] == "r":
                return bytes([0xED, 0x40 | dst[1] << 3])
            if ops[0].strip().lower() == "f":
                return b"\xED\x70"
        if dst == ("r", 7) and port[0] == "mem":
            return bytes([0xDB, c.n8(port[1])])
        raise _bad(op, ops)
    _need(ops, 2, op)
    port, src = operand(ops[0]), operand(ops[1])
    if port == ("ind", "c"):
        if src[0] == "r":
            return bytes([0xED, 0x41 | src[1] << 3])
        if src[0] == "imm" and c.value(src[1]) == 0:
            return b"\xED\x71"
    if port[0] == "mem" and src == ("r", 7):
        return bytes([0xD3, c.n8(port[1])])
    raise _bad(op, ops)


_HANDLERS = {
    "ld": _encode_ld, "inc": _encode_incdec, "dec": _encode_incdec,
    "jp": _encode_jump, "jr": _encode_jump, "call": _encode_jump,
    "djnz": _encode_jump, "ret": _encode_jump, "rst": _encode_jump,
    "push": _encode_stack, "pop": _encode_stack, "ex": _encode_ex,
    "im": _encode_im, "in": _encode_io, "out": _encode_io,
}


def encode(op, operands, symbols, pc, *, sizing=False):
    """Encode one Z80 instruction; `operands` is the split operand list."""
    op = op.lower()
    c = _Context(symbols, pc, sizing)
    if op in NO_OPERAND:
        if operands:
            raise AssemblerError(f"{op!r} takes no operands")
        return NO_OPERAND[op]
    if op in ALU:
        return _encode_alu(c, operands, op)
    if op in ROTATE or op in BIT_OPS:
        return _encode_cb(c, operands, op)
    handler = _HANDLERS.get(op)
    if handler is None:
        raise AssemblerError(f"unknown z80 mnemonic {op!r}")
    return handler(c, operands, op)


# ---------------------------------------------------------------------------
# Source and passes
# ---------------------------------------------------------------------------
class _Statement:
    __slots__ = ("line_no", "label", "op", "operands")

    def __init__(self, line_no, label, op, operands):
        self.line_no, self.label, self.op, self.operands = line_no, label, op, operands


def _strip_comment(raw):
    quote = None
    for index, char in enumerate(raw):
        if quote:
            if char == quote:
                quote = None
        elif char in "\"'":
            # af' is a register, not the start of a string
            if char == "'" and raw[max(0, index - 2):index].lower() == "af":
                continue
            quote = char
        elif char == ";":
            return raw[:index]
    return raw


def parse_source(source):
    statements = []
    for line_no, raw in enumerate(split_lines(source), 1):
        text = _strip_comment(raw).strip()
        if not text:
            continue
        label = ""
        match = re.match(r"^([A-Za-z_.][\w.]*):\s*(.*)$", text)
        if match:
            label, text = match.group(1), match.group(2).strip()
        else:
            # `name equ value` / `name = value` without a colon
            match = re.match(r"^([A-Za-z_.][\w.]*)\s+(?:equ\b|=)\s*(.*)$", text, re.IGNORECASE)
            if match:
                statements.append(_Statement(line_no, match.group(1), "equ", match.group(2).strip()))
                continue
        if not text:
            statements.append(_Statement(line_no, label, "", ""))
            continue
        fields = text.split(None, 1)
        op = fields[0].lower()
        operands = fields[1].strip() if len(fields) > 1 else ""
        if op == "=":
            op = "equ"
        statements.append(_Statement(line_no, label, op, operands))
        if op == "end":
            break
    return statements


def _data_size(st, ctx):
    items = _split_operands(st.operands)
    if st.op in ("db", "defb", "dm", "defm"):
        return sum(len(_string_bytes(i)) if _string_bytes(i) is not None else 1 for i in items)
    if st.op in ("dw", "defw"):
        return 2 * len(items)
    if st.op in ("ds", "defs"):
        count = ctx.value(items[0])
        if count < 0:
            raise AssemblerError("negative reservation count")
        return count
    if st.op == "incbin":
        if len(items) != 2:
            raise AssemblerError("incbin needs start,length")
        return ctx.value(items[1])
    return 0


def _emit_data(st, ctx, rom, fill):
    items = _split_operands(st.operands)
    out = bytearray()
    if st.op in ("db", "defb", "dm", "defm"):
        for item in items:
            text = _string_bytes(item)
            out.extend(text if text is not None else bytes([ctx.n8(item)]))
    elif st.op in ("dw", "defw"):
        for item in items:
            out.extend(_le16(ctx.n16(item)))
    elif st.op in ("ds", "defs"):
        count = ctx.value(items[0])
        value = ctx.check(ctx.value(items[1]), 0, 255, "fill byte") if len(items) > 1 else fill
        out.extend(bytes([value]) * count)
    elif st.op == "incbin":
        start, length = ctx.value(items[0]), ctx.value(items[1])
        if start < 0 or length < 0 or start + length > len(rom):
            raise AssemblerError("incbin outside the supplied image")
        out.extend(rom[start:start + length])
    return bytes(out)


def assemble_z80(source, *, rom=b"", origin=0, fill=0xFF):
    if not 0 <= fill <= 255:
        raise AssemblerError(f"fill byte {fill} outside the range 0..255")
    statements = parse_source(source)
    symbols = {}

    def at(st, message):
        return AssemblerError(f"line {st.line_no}: {message}")

    pc = origin
    for st in statements:
        try:
            ctx = _Context(symbols, pc, True)
            if st.op == "org":
                pc = evaluate(z80_expression(st.operands), symbols, pc)
            if st.label:
                if st.label in symbols:
                    raise AssemblerError(f"duplicate label {st.label!r}")
                symbols[st.label] = pc
            if st.op == "equ":
                if not st.label:
                    raise AssemblerError("equ requires a label")
                symbols[st.label] = evaluate(z80_expression(st.operands), symbols, pc)
                continue
            if st.op in ("org", "end", ""):
                continue
            if st.op in DIRECTIVES:
                pc += _data_size(st, ctx)
            else:
                pc += len(encode(st.op, _split_operands(st.operands), symbols, pc, sizing=True))
        except AssemblerError as exc:
            raise at(st, str(exc)) from None

    image = bytearray()
    listing = []
    pc = origin
    for st in statements:
        try:
            if st.op == "org":
                pc = evaluate(z80_expression(st.operands), symbols, pc)
                continue
            if st.op in ("equ", "end", ""):
                continue
            if pc != origin + len(image):
                raise AssemblerError(
                    f"unfilled gap 0x{origin + len(image):X}..0x{pc:X}; "
                    "use ds or incbin to supply every byte")
            ctx = _Context(symbols, pc, False)
            if st.op in DIRECTIVES:
                data = _emit_data(st, ctx, rom, fill)
            else:
                data = encode(st.op, _split_operands(st.operands), symbols, pc)
        except AssemblerError as exc:
            raise at(st, str(exc)) from None
        if data:
            image.extend(data)
            listing.append(ListingEntry(pc, len(data), st.op, st.operands, data, st.line_no))
            pc += len(data)
    return AssemblyResult(bytes(image), symbols, tuple(listing), origin)
