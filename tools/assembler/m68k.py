"""General 68000 instruction encoder.

Every instruction is encoded from its effective addresses, so any legal
68000 operand combination is accepted and every illegal one is refused.

Rules that keep the output byte-exact and free of guesses:

* No optimisation and no relaxation. `bra` without a size is the word form;
  an absolute address without `.w` is the long form; `add #1,d0` stays the
  `add` encoding and is never turned into `addq` or `addi`.
* Aliases only where the written form has no encoding of its own:
  `add/sub/cmp` to an address register become `adda/suba/cmpa`;
  `add/sub/and/or/eor/cmp` with an immediate source and a non data register
  destination become the immediate (`addi` ...) form; `cmp (Ay)+,(Ax)+` is
  `cmpm`; `and/or/eor` to `ccr`/`sr` are the immediate forms.
* Unsized instructions default to `.w`, the Motorola convention.
* The instruction length depends on the written form only. `encode` with
  `sizing=True` returns bytes of the right length while unknown symbols are
  still undefined, which is how pass one measures each statement.
"""
from __future__ import annotations

from dataclasses import dataclass

from .assembler import AssemblerError, evaluate

CONDITIONS = {
    "t": 0, "f": 1, "hi": 2, "ls": 3, "cc": 4, "hs": 4, "cs": 5, "lo": 5,
    "ne": 6, "eq": 7, "vc": 8, "vs": 9, "pl": 10, "mi": 11, "ge": 12,
    "lt": 13, "gt": 14, "le": 15,
}
STD_SIZE = {"b": 0, "w": 1, "l": 2}
MOVE_SIZE = {"b": 1, "w": 3, "l": 2}

# Effective address kinds and their (mode, register) encoding.
_MODE = {
    "dn": 0, "an": 1, "ind": 2, "postinc": 3, "predec": 4, "disp": 5,
    "index": 6,
}
_MODE7 = {"absw": 0, "absl": 1, "pcdisp": 2, "pcindex": 3, "imm": 4}

ALL = frozenset({"dn", "an", "ind", "postinc", "predec", "disp", "index",
                 "absw", "absl", "pcdisp", "pcindex", "imm"})
DATA = ALL - {"an"}
MEMORY = ALL - {"dn", "an"}
CONTROL = frozenset({"ind", "disp", "index", "absw", "absl", "pcdisp",
                     "pcindex"})
ALTERABLE = ALL - {"pcdisp", "pcindex", "imm"}
DATA_ALT = DATA & ALTERABLE
MEM_ALT = MEMORY & ALTERABLE
CONTROL_ALT = CONTROL & ALTERABLE


@dataclass(frozen=True)
class EA:
    kind: str
    reg: int = 0
    expr: str = ""
    xreg: int = 0
    xaddr: bool = False
    xlong: bool = False

    @property
    def field(self) -> int:
        if self.kind in _MODE:
            return (_MODE[self.kind] << 3) | self.reg
        if self.kind in _MODE7:
            return 0x38 | _MODE7[self.kind]
        raise AssemblerError(f"{self.kind} has no effective-address field")


def _register(text: str):
    """Return ('d'|'a', n) for a data or address register, else None."""
    t = text.strip().lower()
    if t == "sp":
        return ("a", 7)
    if len(t) == 2 and t[0] in "da" and t[1] in "01234567":
        return (t[0], int(t[1]))
    return None


def _matching_open(text: str, close: int) -> int:
    depth = 0
    for index in range(close, -1, -1):
        if text[index] == ")":
            depth += 1
        elif text[index] == "(":
            depth -= 1
            if depth == 0:
                return index
    raise AssemblerError(f"unbalanced parentheses in {text!r}")


def _split_top(text: str) -> list[str]:
    parts, depth, current = [], 0, []
    for char in text:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if char == "," and depth == 0:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    parts.append("".join(current).strip())
    return parts


def _index_register(text: str) -> tuple[int, bool, bool]:
    t = text.strip().lower()
    long = False
    if t.endswith(".l"):
        long, t = True, t[:-2]
    elif t.endswith(".w"):
        t = t[:-2]
    reg = _register(t)
    if reg is None:
        raise AssemblerError(f"bad index register {text!r}")
    return reg[1], reg[0] == "a", long


def parse_ea(text: str) -> EA:
    t = text.strip()
    low = t.lower()
    if not t:
        raise AssemblerError("missing operand")
    reg = _register(t)
    if reg is not None:
        return EA("dn" if reg[0] == "d" else "an", reg[1])
    if low in ("sr", "ccr", "usp"):
        return EA(low)
    if t.startswith("#"):
        return EA("imm", expr=t[1:])
    if low.endswith(")+"):
        inner = _register(t[t.index("(") + 1:-2]) if t.startswith("(") else None
        if inner is None or inner[0] != "a":
            raise AssemblerError(f"bad postincrement operand {text!r}")
        return EA("postinc", inner[1])
    for suffix, kind in ((".w", "absw"), (".l", "absl")):
        if low.endswith(suffix):
            body = t[:-2].strip()
            if body.startswith("(") and body.endswith(")") and \
                    _matching_open(body, len(body) - 1) == 0:
                body = body[1:-1]
            return EA(kind, expr=body)
    if t.endswith(")"):
        open_at = _matching_open(t, len(t) - 1)
        prefix = t[:open_at].strip()
        parts = _split_top(t[open_at + 1:-1])
        first = parts[0].strip().lower()
        base = _register(first)
        if base is not None or first == "pc":
            disp = prefix
            rest = parts[1:]
        elif len(parts) >= 2 and (_register(parts[1]) or parts[1].strip().lower() == "pc"):
            if prefix:
                raise AssemblerError(f"bad operand {text!r}")
            disp = parts[0]
            first = parts[1].strip().lower()
            base = _register(first)
            rest = parts[2:]
        else:
            # A parenthesised expression with no register: absolute long.
            return EA("absl", expr=t)
        if len(rest) > 1:
            raise AssemblerError(f"too many index terms in {text!r}")
        if first == "pc":
            if rest:
                xreg, xaddr, xlong = _index_register(rest[0])
                return EA("pcindex", 0, disp or "*", xreg, xaddr, xlong)
            return EA("pcdisp", 0, disp or "*")
        if base[0] != "a":
            raise AssemblerError(f"base register must be an address register in {text!r}")
        if rest:
            xreg, xaddr, xlong = _index_register(rest[0])
            return EA("index", base[1], disp or "0", xreg, xaddr, xlong)
        if prefix == "-":
            return EA("predec", base[1])
        if not disp:
            return EA("ind", base[1])
        return EA("disp", base[1], disp)
    return EA("absl", expr=t)


def parse_reglist(text: str) -> int | None:
    """Return a D0..A7 bitmask (bit 0 = D0, bit 15 = A7) or None."""
    mask = 0
    for part in text.strip().split("/"):
        bounds = part.split("-")
        if len(bounds) == 1:
            reg = _register(bounds[0])
            if reg is None:
                return None
            mask |= 1 << (reg[1] + (8 if reg[0] == "a" else 0))
        elif len(bounds) == 2:
            low, high = _register(bounds[0]), _register(bounds[1])
            if low is None or high is None:
                return None
            lo = low[1] + (8 if low[0] == "a" else 0)
            hi = high[1] + (8 if high[0] == "a" else 0)
            if lo > hi:
                raise AssemblerError(f"descending register range {part!r}")
            for index in range(lo, hi + 1):
                mask |= 1 << index
        else:
            return None
    return mask


def _be16(value: int) -> bytes:
    return (value & 0xFFFF).to_bytes(2, "big")


def _be32(value: int) -> bytes:
    return (value & 0xFFFFFFFF).to_bytes(4, "big")


class Encoder:
    def __init__(self, symbols: dict[str, int], pc: int, sizing: bool) -> None:
        self.symbols = symbols
        self.pc = pc
        self.sizing = sizing

    # -- values ----------------------------------------------------------
    def value(self, text: str) -> int:
        try:
            return evaluate(text, self.symbols, self.pc)
        except AssemblerError as exc:
            if self.sizing and "undefined symbol" in str(exc):
                return 0
            raise

    def check(self, value: int, low: int, high: int, what: str) -> int:
        if not self.sizing and not low <= value <= high:
            raise AssemblerError(f"{what} {value} outside the range {low}..{high}")
        return value

    # -- effective addresses ---------------------------------------------
    def ea(self, text: str, allowed: frozenset, what: str) -> EA:
        ea = parse_ea(text)
        if ea.kind not in allowed:
            raise AssemblerError(f"{what}: addressing mode of {text!r} not allowed")
        return ea

    def extension(self, ea: EA, size: str, at: int) -> bytes:
        """Extension words for `ea`; `at` is the address of the first one."""
        kind = ea.kind
        if kind in ("dn", "an", "ind", "postinc", "predec"):
            return b""
        if kind == "disp":
            value = self.check(self.value(ea.expr), -0x8000, 0x7FFF, "16-bit displacement")
            return _be16(value)
        if kind == "index":
            value = self.check(self.value(ea.expr), -0x80, 0x7F, "8-bit displacement")
            return _be16(self._brief(ea, value))
        if kind == "absw":
            value = self.value(ea.expr)
            if not self.sizing and not (-0x8000 <= value <= 0xFFFF or
                                        0xFFFF8000 <= value <= 0xFFFFFFFF):
                raise AssemblerError(f"absolute short address {value:#x} out of range")
            return _be16(value)
        if kind == "absl":
            value = self.check(self.value(ea.expr), -0x80000000, 0xFFFFFFFF, "absolute long address")
            return _be32(value)
        if kind == "pcdisp":
            delta = self.value(ea.expr) - at
            return _be16(self.check(delta, -0x8000, 0x7FFF, "PC displacement"))
        if kind == "pcindex":
            delta = self.check(self.value(ea.expr) - at, -0x80, 0x7F, "PC index displacement")
            return _be16(self._brief(ea, delta))
        if kind == "imm":
            value = self.value(ea.expr)
            if size == "b":
                return _be16(self.check(value, -0x80, 0xFF, "byte immediate") & 0xFF)
            if size == "w":
                return _be16(self.check(value, -0x8000, 0xFFFF, "word immediate"))
            return _be32(self.check(value, -0x80000000, 0xFFFFFFFF, "long immediate"))
        raise AssemblerError(f"{kind} cannot be encoded here")

    @staticmethod
    def _brief(ea: EA, disp: int) -> int:
        return ((ea.xaddr << 15) | (ea.xreg << 12) | (ea.xlong << 11)
                | (disp & 0xFF))

    def build(self, opword: int, *parts) -> bytes:
        """Opcode word followed by raw bytes or (EA, size) extensions."""
        out = bytearray(_be16(opword))
        for part in parts:
            if isinstance(part, (bytes, bytearray)):
                out.extend(part)
            else:
                ea, size = part
                out.extend(self.extension(ea, size, self.pc + len(out)))
        return bytes(out)


# ---------------------------------------------------------------------------
# Mnemonic dispatch
# ---------------------------------------------------------------------------
_SIMPLE = {"nop": 0x4E71, "rts": 0x4E75, "rte": 0x4E73, "rtr": 0x4E77,
           "reset": 0x4E70, "trapv": 0x4E76, "illegal": 0x4AFC}
_SHIFT_TYPES = {"as": 0, "ls": 1, "rox": 2, "ro": 3}
_IMMEDIATE_OPS = {"ori": 0, "andi": 1, "subi": 2, "addi": 3, "eori": 5, "cmpi": 6}
_BIT_OPS = {"btst": 0, "bchg": 1, "bclr": 2, "bset": 3}


def _split_mnemonic(op: str) -> tuple[str, str | None]:
    op = op.lower()
    if "." in op:
        base, size = op.rsplit(".", 1)
        if size not in ("b", "w", "l", "s"):
            raise AssemblerError(f"bad size suffix in {op!r}")
        return base, size
    return op, None


def _need(operands: list[str], count: int, op: str) -> None:
    if len(operands) != count:
        raise AssemblerError(f"{op!r} expects {count} operand(s), got {len(operands)}")


def _sized(size: str | None, allowed: str, op: str, default: str = "w") -> str:
    size = size or default
    if size not in allowed:
        raise AssemblerError(f"{op!r} does not take size .{size}")
    return size


def _shift_parts(base: str):
    if base[-1] not in "lr":
        return None
    kind = base[:-1]
    if kind not in _SHIFT_TYPES:
        return None
    return _SHIFT_TYPES[kind], 1 if base[-1] == "l" else 0


def is_instruction(op: str) -> bool:
    try:
        base, _ = _split_mnemonic(op)
    except AssemblerError:
        return False
    return _handler(base) is not None


def encode(op: str, operands: list[str], symbols: dict[str, int], pc: int,
           *, sizing: bool = False) -> bytes:
    base, size = _split_mnemonic(op)
    handler = _handler(base)
    if handler is None:
        raise AssemblerError(f"unknown mnemonic {op!r}")
    if pc & 1 and not sizing:
        raise AssemblerError(f"instruction at odd address {pc:#x}")
    return handler(Encoder(symbols, pc, sizing), base, size, operands, op)


def _handler(base: str):
    if base in _SIMPLE:
        return _enc_simple
    if base in _BIT_OPS:
        return _enc_bit
    if base in ("bra", "bsr") or (base.startswith("b") and base[1:] in CONDITIONS
                                  and base[1:] not in ("t", "f")):
        return _enc_branch
    if base == "dbra" or (base.startswith("db") and base[2:] in CONDITIONS):
        return _enc_dbcc
    if base.startswith("s") and base[1:] in CONDITIONS:
        return _enc_scc
    if _shift_parts(base):
        return _enc_shift
    if base in _IMMEDIATE_OPS:
        return _enc_immediate
    return _HANDLERS.get(base)


def _enc_simple(e, base, size, ops, op):
    _need(ops, 0, op)
    return _be16(_SIMPLE[base])


def _enc_stop(e, base, size, ops, op):
    _need(ops, 1, op)
    return e.build(0x4E72, (e.ea(ops[0], {"imm"}, op), "w"))


def _enc_trap(e, base, size, ops, op):
    _need(ops, 1, op)
    ea = e.ea(ops[0], {"imm"}, op)
    vector = e.check(e.value(ea.expr), 0, 15, "trap vector")
    return _be16(0x4E40 | (vector & 15))


def _enc_link(e, base, size, ops, op):
    _need(ops, 2, op)
    an = e.ea(ops[0], {"an"}, op)
    return e.build(0x4E50 | an.reg, (e.ea(ops[1], {"imm"}, op), "w"))


def _enc_unlk(e, base, size, ops, op):
    _need(ops, 1, op)
    return _be16(0x4E58 | e.ea(ops[0], {"an"}, op).reg)


def _enc_swap(e, base, size, ops, op):
    _need(ops, 1, op)
    _sized(size, "w", op)
    return _be16(0x4840 | e.ea(ops[0], {"dn"}, op).reg)


def _enc_ext(e, base, size, ops, op):
    _need(ops, 1, op)
    size = _sized(size, "wl", op)
    return _be16((0x4880 if size == "w" else 0x48C0) | e.ea(ops[0], {"dn"}, op).reg)


def _branch_target(e, text):
    return e.value(text)


def _enc_branch(e, base, size, ops, op):
    _need(ops, 1, op)
    cond = {"bra": 0, "bsr": 1}.get(base)
    if cond is None:
        cond = CONDITIONS[base[1:]]
    target = _branch_target(e, ops[0])
    delta = target - (e.pc + 2)
    if not e.sizing and delta & 1:
        raise AssemblerError(f"branch displacement {delta} is not even")
    if size in ("s", "b"):
        e.check(delta, -128, 127, "8-bit branch displacement")
        if not e.sizing and delta == 0:
            raise AssemblerError("short branch to the next instruction has no encoding")
        return _be16(0x6000 | (cond << 8) | (delta & 0xFF))
    if size not in (None, "w"):
        raise AssemblerError(f"{op!r}: the 68000 has no .{size} branch")
    e.check(delta, -0x8000, 0x7FFF, "16-bit branch displacement")
    return _be16(0x6000 | (cond << 8)) + _be16(delta)


def _enc_dbcc(e, base, size, ops, op):
    _need(ops, 2, op)
    _sized(size, "w", op)
    cond = 1 if base == "dbra" else CONDITIONS[base[2:]]
    dn = e.ea(ops[0], {"dn"}, op)
    delta = e.check(_branch_target(e, ops[1]) - (e.pc + 2), -0x8000, 0x7FFF,
                    "16-bit branch displacement")
    if not e.sizing and delta & 1:
        raise AssemblerError(f"branch displacement {delta} is not even")
    return _be16(0x50C8 | (cond << 8) | dn.reg) + _be16(delta)


def _enc_scc(e, base, size, ops, op):
    _need(ops, 1, op)
    _sized(size, "b", op, "b")
    ea = e.ea(ops[0], DATA_ALT, op)
    return e.build(0x50C0 | (CONDITIONS[base[1:]] << 8) | ea.field, (ea, "b"))


def _enc_moveq(e, base, size, ops, op):
    _need(ops, 2, op)
    _sized(size, "l", op, "l")
    imm = e.ea(ops[0], {"imm"}, op)
    value = e.value(imm.expr)
    if 0xFFFFFF80 <= value <= 0xFFFFFFFF:
        value -= 1 << 32  # the long a sign-extended byte produces
    value = e.check(value, -128, 255, "moveq immediate")
    return _be16(0x7000 | (e.ea(ops[1], {"dn"}, op).reg << 9) | (value & 0xFF))


def _enc_move(e, base, size, ops, op):
    _need(ops, 2, op)
    src, dst = parse_ea(ops[0]), parse_ea(ops[1])
    if dst.kind == "sr":
        _sized(size, "w", op)
        src = e.ea(ops[0], DATA, op)
        return e.build(0x46C0 | src.field, (src, "w"))
    if dst.kind == "ccr":
        _sized(size, "w", op)
        src = e.ea(ops[0], DATA, op)
        return e.build(0x44C0 | src.field, (src, "w"))
    if src.kind == "sr":
        _sized(size, "w", op)
        dst = e.ea(ops[1], DATA_ALT, op)
        return e.build(0x40C0 | dst.field, (dst, "w"))
    if dst.kind == "usp":
        _sized(size, "l", op, "l")
        return _be16(0x4E60 | e.ea(ops[0], {"an"}, op).reg)
    if src.kind == "usp":
        _sized(size, "l", op, "l")
        return _be16(0x4E68 | e.ea(ops[1], {"an"}, op).reg)
    if dst.kind == "an" or base == "movea":
        return _enc_movea(e, "movea", size, ops, op)
    size = _sized(size, "bwl", op)
    src = e.ea(ops[0], ALL if size != "b" else DATA, op)
    dst = e.ea(ops[1], DATA_ALT, op)
    dst_field = ((dst.field & 7) << 3) | (dst.field >> 3)
    opword = (MOVE_SIZE[size] << 12) | (dst_field << 6) | src.field
    return e.build(opword, (src, size), (dst, size))


def _enc_movea(e, base, size, ops, op):
    _need(ops, 2, op)
    size = _sized(size, "wl", op)
    src = e.ea(ops[0], ALL, op)
    dst = e.ea(ops[1], {"an"}, op)
    return e.build((MOVE_SIZE[size] << 12) | (dst.reg << 9) | 0x40 | src.field, (src, size))


def _enc_lea(e, base, size, ops, op):
    _need(ops, 2, op)
    _sized(size, "l", op, "l")
    src = e.ea(ops[0], CONTROL, op)
    an = e.ea(ops[1], {"an"}, op)
    return e.build(0x41C0 | (an.reg << 9) | src.field, (src, "l"))


def _enc_control1(e, base, size, ops, op):
    _need(ops, 1, op)
    if base == "pea":
        _sized(size, "l", op, "l")
    elif size is not None:
        raise AssemblerError(f"{op!r} takes no size")
    ea = e.ea(ops[0], CONTROL, op)
    opword = {"pea": 0x4840, "jsr": 0x4E80, "jmp": 0x4EC0}[base]
    return e.build(opword | ea.field, (ea, "l"))


def _enc_chk(e, base, size, ops, op):
    _need(ops, 2, op)
    _sized(size, "w", op)
    src = e.ea(ops[0], DATA, op)
    dn = e.ea(ops[1], {"dn"}, op)
    return e.build(0x4180 | (dn.reg << 9) | src.field, (src, "w"))


def _enc_unary(e, base, size, ops, op):
    _need(ops, 1, op)
    size = _sized(size, "bwl", op)
    ea = e.ea(ops[0], DATA_ALT, op)
    opword = {"negx": 0x4000, "clr": 0x4200, "neg": 0x4400, "not": 0x4600,
              "tst": 0x4A00}[base]
    return e.build(opword | (STD_SIZE[size] << 6) | ea.field, (ea, size))


def _enc_byte_unary(e, base, size, ops, op):
    _need(ops, 1, op)
    _sized(size, "b", op, "b")
    ea = e.ea(ops[0], DATA_ALT, op)
    return e.build({"nbcd": 0x4800, "tas": 0x4AC0}[base] | ea.field, (ea, "b"))


def _enc_quick(e, base, size, ops, op):
    _need(ops, 2, op)
    size = _sized(size, "bwl", op)
    imm = e.ea(ops[0], {"imm"}, op)
    quantity = e.check(e.value(imm.expr), 1, 8, "quick immediate")
    ea = e.ea(ops[1], ALTERABLE if size != "b" else DATA_ALT, op)
    opword = (0x5000 if base == "addq" else 0x5100) | ((quantity & 7) << 9)
    return e.build(opword | (STD_SIZE[size] << 6) | ea.field, (ea, size))


def _enc_immediate(e, base, size, ops, op):
    _need(ops, 2, op)
    code = _IMMEDIATE_OPS[base]
    imm = e.ea(ops[0], {"imm"}, op)
    dst = parse_ea(ops[1])
    if dst.kind in ("ccr", "sr"):
        if base not in ("ori", "andi", "eori"):
            raise AssemblerError(f"{op!r} cannot target {dst.kind}")
        width = "b" if dst.kind == "ccr" else "w"
        _sized(size, width, op, width)
        return e.build((code << 9) | (0x3C if width == "b" else 0x7C), (imm, width))
    size = _sized(size, "bwl", op)
    dst = e.ea(ops[1], DATA_ALT, op)
    return e.build((code << 9) | (STD_SIZE[size] << 6) | dst.field, (imm, size), (dst, size))


def _enc_bit(e, base, size, ops, op):
    _need(ops, 2, op)
    kind = _BIT_OPS[base]
    src = parse_ea(ops[0])
    allowed = DATA if base == "btst" else DATA_ALT
    if src.kind == "imm":
        allowed = allowed - {"imm"}
    dst = e.ea(ops[1], allowed, op)
    width = "l" if dst.kind == "dn" else "b"
    if size is not None and size != width:
        raise AssemblerError(f"{op!r}: bit operations on {'a register' if width == 'l' else 'memory'} are .{width}")
    if src.kind == "dn":
        return e.build(0x0100 | (src.reg << 9) | (kind << 6) | dst.field, (dst, "b"))
    if src.kind != "imm":
        raise AssemblerError(f"{op!r}: bit number must be a data register or immediate")
    number = e.check(e.value(src.expr), 0, 31 if width == "l" else 7, "bit number")
    return e.build(0x0800 | (kind << 6) | dst.field, _be16(number), (dst, "b"))


def _enc_movep(e, base, size, ops, op):
    _need(ops, 2, op)
    size = _sized(size, "wl", op)
    first, second = parse_ea(ops[0]), parse_ea(ops[1])
    if first.kind == "dn" and second.kind in ("disp", "ind"):
        dn, mem, opmode = first, second, 6 if size == "w" else 7
    elif second.kind == "dn" and first.kind in ("disp", "ind"):
        dn, mem, opmode = second, first, 4 if size == "w" else 5
    else:
        raise AssemblerError(f"{op!r} needs a data register and d16(An)")
    disp = mem if mem.kind == "disp" else EA("disp", mem.reg, "0")
    return e.build(0x0108 | (dn.reg << 9) | (opmode << 6) | mem.reg, (disp, "w"))


def _enc_movem(e, base, size, ops, op):
    _need(ops, 2, op)
    size = _sized(size, "wl", op)
    sz = 0 if size == "w" else 1

    def mask_of(text):
        text = text.strip()
        if text.startswith("#"):
            return e.check(e.value(text[1:]), 0, 0xFFFF, "movem mask")
        mask = parse_reglist(text)
        if mask is None:
            raise AssemblerError(f"bad register list {text!r}")
        return mask

    second = ops[1].strip()
    if not second.startswith("#") and parse_reglist(second) is None:
        # registers to memory
        mask = mask_of(ops[0])
        ea = e.ea(ops[1], CONTROL_ALT | {"predec"}, op)
        if ea.kind == "predec":
            mask = int(f"{mask:016b}"[::-1], 2)
        return e.build(0x4880 | (sz << 6) | ea.field, _be16(mask), (ea, size))
    mask = mask_of(ops[1])
    ea = e.ea(ops[0], CONTROL | {"postinc"}, op)
    return e.build(0x4C80 | (sz << 6) | ea.field, _be16(mask), (ea, size))


def _enc_shift(e, base, size, ops, op):
    kind, left = _shift_parts(base)
    if len(ops) == 1 and parse_ea(ops[0]).kind != "dn":
        _sized(size, "w", op)
        ea = e.ea(ops[0], MEM_ALT, op)
        return e.build(0xE0C0 | (kind << 9) | (left << 8) | ea.field, (ea, "w"))
    size = _sized(size, "bwl", op)
    if len(ops) == 1:
        ops = ["#1", ops[0]]
    _need(ops, 2, op)
    dst = e.ea(ops[1], {"dn"}, op)
    src = parse_ea(ops[0])
    if src.kind == "imm":
        count = e.check(e.value(src.expr), 1, 8, "shift count")
        field, ir = count & 7, 0
    elif src.kind == "dn":
        field, ir = src.reg, 1
    else:
        raise AssemblerError(f"{op!r}: shift count must be #1..#8 or a data register")
    return _be16(0xE000 | (field << 9) | (left << 8) | (STD_SIZE[size] << 6)
                 | (ir << 5) | (kind << 3) | dst.reg)


def _enc_arith(e, base, size, ops, op):
    """add, sub, and, or, cmp, eor with their alias rules."""
    _need(ops, 2, op)
    src, dst = parse_ea(ops[0]), parse_ea(ops[1])
    if dst.kind == "an" and base in ("add", "sub", "cmp"):
        return _enc_address_arith(e, base + "a", size, ops, op)
    if dst.kind in ("ccr", "sr") and base in ("and", "or", "eor"):
        return _enc_immediate(e, base + "i", size, ops, op)
    if src.kind == "imm" and (dst.kind != "dn" or base == "eor"):
        return _enc_immediate(e, base + "i", size, ops, op)
    if base == "cmp" and src.kind == "postinc" and dst.kind == "postinc":
        return _enc_cmpm(e, "cmpm", size, ops, op)
    size = _sized(size, "bwl", op)
    group = {"or": 0x8000, "sub": 0x9000, "cmp": 0xB000, "eor": 0xB000,
             "and": 0xC000, "add": 0xD000}[base]
    if base == "eor":
        dn = e.ea(ops[0], {"dn"}, op)
        ea = e.ea(ops[1], DATA_ALT, op)
        return e.build(group | (dn.reg << 9) | 0x100 | (STD_SIZE[size] << 6) | ea.field, (ea, size))
    if dst.kind == "dn":
        allowed = ALL if base in ("add", "sub", "cmp") and size != "b" else DATA
        ea = e.ea(ops[0], allowed, op)
        return e.build(group | (dst.reg << 9) | (STD_SIZE[size] << 6) | ea.field, (ea, size))
    if base == "cmp":
        raise AssemblerError(f"{op!r}: destination must be a data register")
    dn = e.ea(ops[0], {"dn"}, op)
    ea = e.ea(ops[1], MEM_ALT, op)
    return e.build(group | (dn.reg << 9) | 0x100 | (STD_SIZE[size] << 6) | ea.field, (ea, size))


def _enc_address_arith(e, base, size, ops, op):
    _need(ops, 2, op)
    size = _sized(size, "wl", op)
    src = e.ea(ops[0], ALL, op)
    an = e.ea(ops[1], {"an"}, op)
    group = {"adda": 0xD000, "suba": 0x9000, "cmpa": 0xB000}[base]
    opmode = 0x0C0 if size == "w" else 0x1C0
    return e.build(group | (an.reg << 9) | opmode | src.field, (src, size))


def _enc_extended(e, base, size, ops, op):
    """addx, subx, abcd, sbcd."""
    _need(ops, 2, op)
    if base in ("abcd", "sbcd"):
        _sized(size, "b", op, "b")
        size_bits = 0
    else:
        size_bits = STD_SIZE[_sized(size, "bwl", op)] << 6
    src, dst = parse_ea(ops[0]), parse_ea(ops[1])
    if src.kind == dst.kind == "dn":
        rm = 0
    elif src.kind == dst.kind == "predec":
        rm = 8
    else:
        raise AssemblerError(f"{op!r} needs Dy,Dx or -(Ay),-(Ax)")
    group = {"addx": 0xD100, "subx": 0x9100, "abcd": 0xC100, "sbcd": 0x8100}[base]
    return _be16(group | (dst.reg << 9) | size_bits | rm | src.reg)


def _enc_cmpm(e, base, size, ops, op):
    _need(ops, 2, op)
    size = _sized(size, "bwl", op)
    src = e.ea(ops[0], {"postinc"}, op)
    dst = e.ea(ops[1], {"postinc"}, op)
    return _be16(0xB108 | (dst.reg << 9) | (STD_SIZE[size] << 6) | src.reg)


def _enc_muldiv(e, base, size, ops, op):
    _need(ops, 2, op)
    _sized(size, "w", op)
    src = e.ea(ops[0], DATA, op)
    dn = e.ea(ops[1], {"dn"}, op)
    group = {"mulu": 0xC0C0, "muls": 0xC1C0, "divu": 0x80C0, "divs": 0x81C0}[base]
    return e.build(group | (dn.reg << 9) | src.field, (src, "w"))


def _enc_exg(e, base, size, ops, op):
    _need(ops, 2, op)
    _sized(size, "l", op, "l")
    first, second = parse_ea(ops[0]), parse_ea(ops[1])
    kinds = (first.kind, second.kind)
    if kinds == ("dn", "dn"):
        return _be16(0xC140 | (first.reg << 9) | second.reg)
    if kinds == ("an", "an"):
        return _be16(0xC148 | (first.reg << 9) | second.reg)
    if kinds == ("dn", "an"):
        return _be16(0xC188 | (first.reg << 9) | second.reg)
    if kinds == ("an", "dn"):
        return _be16(0xC188 | (second.reg << 9) | first.reg)
    raise AssemblerError(f"{op!r} needs two registers")


_HANDLERS = {
    "stop": _enc_stop, "trap": _enc_trap, "link": _enc_link, "unlk": _enc_unlk,
    "swap": _enc_swap, "ext": _enc_ext, "moveq": _enc_moveq, "move": _enc_move,
    "movea": _enc_movea, "lea": _enc_lea, "pea": _enc_control1,
    "jsr": _enc_control1, "jmp": _enc_control1, "chk": _enc_chk,
    "negx": _enc_unary, "clr": _enc_unary, "neg": _enc_unary, "not": _enc_unary,
    "tst": _enc_unary, "nbcd": _enc_byte_unary, "tas": _enc_byte_unary,
    "addq": _enc_quick, "subq": _enc_quick, "movep": _enc_movep,
    "movem": _enc_movem, "add": _enc_arith, "sub": _enc_arith,
    "and": _enc_arith, "or": _enc_arith, "eor": _enc_arith, "cmp": _enc_arith,
    "adda": _enc_address_arith, "suba": _enc_address_arith,
    "cmpa": _enc_address_arith, "addx": _enc_extended, "subx": _enc_extended,
    "abcd": _enc_extended, "sbcd": _enc_extended, "cmpm": _enc_cmpm,
    "mulu": _enc_muldiv, "muls": _enc_muldiv, "divu": _enc_muldiv,
    "divs": _enc_muldiv, "exg": _enc_exg,
}
