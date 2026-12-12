"""Register values at an instruction, found by walking back over every path.

`register_values(index, address, register)` answers "what can `register` hold
when the instruction at `address` runs?" for 68000 code that is already
decoded (a chain of records). It walks back over every predecessor - the
instruction that falls through, every branch to the address, the return of
a call when the callee does not write the register, and, at the entry of a
routine, every call to it - until an instruction sets the register, then
replays that instruction. The paths are joined: the answer is a set of terms.

Terms (`Term.kind`):

* ``const``   a number; ``mask`` holds the bits that are known (a word or byte
  write to a data register leaves the other bits as they were);
* ``load``    a ``size`` read at ``value + disp`` (+ the ``index`` register when
  there is one): an entry of a table, or a RAM variable. A read from the ROM
  image without an index is done, and becomes a ``const``;
* ``offset``  ``base`` + the signed word read at ``value + disp + index``
  (``ADDA.W d(An,Dx.W),An``): a table of word offsets;
* ``address`` ``value + disp + index`` (``LEA d(An,Dx.W),Am``);
* ``unknown`` anything else, with the ``reason`` and the instruction (``at``).

`call_arguments(index, target, registers)` does this at every call (and
every branch) to a routine. Only static evidence is used: an entry reached
through a table, a vector or a pointer (`entries`) adds an unknown term.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

FULL = 0xFFFFFFFF
SIZES = {"B": 1, "W": 2, "L": 4}
MASKS = {"B": 0xFF, "W": 0xFFFF, "L": FULL}
REGISTERS = tuple(f"D{i}" for i in range(8)) + tuple(f"A{i}" for i in range(7))

_NO_WRITE = {"CMP", "CMPA", "CMPI", "CMPM", "TST", "BTST", "CHK", "PEA", "JMP", "JSR",
             "BSR", "BRA", "NOP", "RTS", "RTE", "RTR", "TRAP", "TRAPV", "STOP", "RESET",
             "ILLEGAL"}
_BRANCH = re.compile(r"^B(HI|LS|CC|HS|CS|LO|NE|EQ|VC|VS|PL|MI|GE|LT|GT|LE|T|F)$")
_IMMEDIATE = re.compile(r"^#(-?)\$?([0-9A-F]+)$")
_ABSOLUTE = re.compile(r"^\(\$([0-9A-F]+)\)\.([WL])$")
_PC = re.compile(r"^\$([0-9A-F]+)\(PC\)$")
_PC_INDEX = re.compile(r"^\$([0-9A-F]+)\(PC,([AD][0-7]\.[WL])\)$")
_DISPLACEMENT = re.compile(r"^(-?)\$([0-9A-F]+)\((A[0-7]|SP)\)$")
_INDEXED = re.compile(r"^(-?)\$([0-9A-F]+)\((A[0-7]|SP),([AD][0-7]\.[WL])\)$")
_INDIRECT = re.compile(r"^\((A[0-7]|SP)\)$")
_POST = re.compile(r"^\((A[0-7]|SP)\)\+$")
_PRE = re.compile(r"^-\((A[0-7]|SP)\)$")
_REGISTER = re.compile(r"^(D[0-7]|A[0-7]|SP)$")


@dataclass(frozen=True)
class Term:
    kind: str
    value: int = 0
    mask: int = FULL
    size: str = ""
    disp: int = 0
    index: str = ""
    base: int = 0
    reason: str = ""
    at: int | None = None

    def text(self) -> str:
        where = f"${self.value:06X}" + (f"{self.disp:+#x}".replace("0x", "$") if self.disp else "")
        where += f"+{self.index}" if self.index else ""
        if self.kind == "const":
            digits = f"{self.value & FULL:08X}"
            shown = "".join(d if (self.mask >> (28 - 4 * i)) & 0xF == 0xF else "?"
                            for i, d in enumerate(digits))
            return f"${shown}"
        if self.kind == "load":
            return f"{self.size}[{where}]"
        if self.kind == "offset":
            return f"${self.base:06X}+W[{where}]"
        if self.kind == "address":
            return where
        return "?" + (f" ({self.reason} at ${self.at:06X})" if self.at is not None
                      else f" ({self.reason})")

    def as_dict(self) -> dict:
        out = {"kind": self.kind, "text": self.text()}
        if self.kind == "const":
            out.update(value=self.value, mask=self.mask)
        elif self.kind == "unknown":
            out.update(reason=self.reason, at=self.at)
        else:
            out.update(value=self.value, disp=self.disp, index=self.index)
            if self.kind == "load":
                out["size"] = self.size
            if self.kind == "offset":
                out["base"] = self.base
        return out


def const(value: int, mask: int = FULL) -> Term:
    return Term("const", value & mask, mask)


def unknown(reason: str, at: int | None = None) -> Term:
    return Term("unknown", reason=reason, at=at)


# A path that came back to a query still being answered. It is kept through
# plain copies and dropped only by the outermost join: every operation that
# derives a new value from it gives an unknown (the value changes around a loop).
_CYCLE = Term("cycle")


def _derived(term: Term, reason: str, at: int) -> Term:
    if term is _CYCLE:
        return unknown("changes around a loop", at)
    return unknown(f"{reason} from {term.text()}" if term.kind != "unknown" else reason, at)


def split_operands(text: str) -> list[str]:
    """Operands split at the commas outside parentheses."""
    parts, depth, current = [], 0, ""
    for char in text:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if char == "," and depth == 0:
            parts.append(current.strip())
            current = ""
        else:
            current += char
    if current.strip():
        parts.append(current.strip())
    return parts


def _canonical(register: str) -> str:
    register = register.upper()
    return "A7" if register == "SP" else register


def register_list(text: str) -> set[str]:
    """Registers of a MOVEM list such as ``D0-D3/A0/A2-A4``."""
    out = set()
    if "(" in text or "#" in text:
        return out
    for part in text.upper().split("/"):
        if "-" in part:
            first, last = part.split("-")
            if first[0] != last[0]:
                return set()
            out.update(f"{first[0]}{i}" for i in range(int(first[1]), int(last[1]) + 1))
        elif _REGISTER.match(part):
            out.add(_canonical(part))
    return out


def _split_mnemonic(record) -> tuple[str, str]:
    name, _, size = record.mnemonic.upper().partition(".")
    return name, size


def writes(record, register: str) -> bool:
    """True when `record` may change `register` (D0-D7, A0-A6)."""
    register = _canonical(register)
    name, _ = _split_mnemonic(record)
    operands = split_operands(record.operands.upper())
    for operand in operands:
        moved = _POST.match(operand) or _PRE.match(operand)
        if moved and _canonical(moved.group(1)) == register:
            return True
    if name == "MOVEM":
        return len(operands) == 2 and register in register_list(operands[1])
    if name == "EXG":
        return register in {_canonical(o) for o in operands}
    if name.startswith("DB") or name == "LINK":
        return bool(operands) and _canonical(operands[0]) == register
    if name in _NO_WRITE or _BRANCH.match(name) or not operands:
        return False
    return _canonical(operands[-1]) == register


def _immediate(operand: str) -> int | None:
    match = _IMMEDIATE.match(operand)
    if not match:
        return None
    value = int(match.group(2), 16)
    return -value if match.group(1) else value


def _signed(value: int, size: str) -> int:
    bits = SIZES[size] * 8
    value &= (1 << bits) - 1
    return value - (1 << bits) if value >> (bits - 1) else value


@dataclass
class CodeIndex:
    """Decoded instructions of an image, indexed for walking back.

    `entries`: instruction starts reached in ways the records do not show
    (vectors, table targets, pointers to code, indirect jumps).
    """
    records: list
    data: bytes = b""
    entries: set = field(default_factory=set)

    def __post_init__(self):
        self.by_start = {r.address: r for r in self.records}
        self.by_end = {r.address + r.length: r for r in self.records}
        self.sources: dict[int, list] = {}
        self.callers: dict[int, list] = {}
        for r in self.records:
            if r.target is None:
                continue
            if r.flow == "call":
                self.callers.setdefault(r.target, []).append(r)
            elif r.flow in ("conditional_branch", "unconditional_branch"):
                self.sources.setdefault(r.target, []).append(r)
        self._clobbers: dict[tuple[int, str], bool] = {}

    # Callees ---------------------------------------------------------------
    def _saves(self, entry: int, register: str) -> bool:
        """The routine saves `register` on the stack first and restores it
        right before every return of its body."""
        first = self.by_start.get(entry)
        if first is None or _split_mnemonic(first)[0] != "MOVEM":
            return False
        operands = split_operands(first.operands.upper())
        if len(operands) != 2 or not _PRE.match(operands[1]) or \
                _canonical(_PRE.match(operands[1]).group(1)) != "A7" or \
                register not in register_list(operands[0]):
            return False
        body, _ = self._body(entry)
        returns = [r for r in body if r.flow == "return"]
        for r in returns:
            restore = self.by_end.get(r.address)
            if restore is None or _split_mnemonic(restore)[0] != "MOVEM":
                return False
            parts = split_operands(restore.operands.upper())
            if len(parts) != 2 or not _POST.match(parts[0]) or \
                    register not in register_list(parts[1]):
                return False
        return bool(returns)

    def _body(self, entry: int) -> tuple[list, bool]:
        """Records reachable from `entry` without entering calls, and whether
        a jump leaves the decoded code (target unknown)."""
        seen, todo, body, opaque = set(), [entry], [], False
        while todo:
            address = todo.pop()
            if address in seen:
                continue
            seen.add(address)
            record = self.by_start.get(address)
            if record is None:
                opaque = True
                continue
            body.append(record)
            following = address + record.length
            if record.flow in ("sequential", "call"):
                todo.append(following)
            elif record.flow == "conditional_branch":
                todo.append(following)
                if record.target is not None:
                    todo.append(record.target)
            elif record.flow == "unconditional_branch":
                if record.target is None:
                    opaque = True
                else:
                    todo.append(record.target)
        return body, opaque

    def clobbers(self, entry: int | None, register: str) -> bool:
        """True when a call to `entry` may return with `register` changed."""
        if entry is None:
            return True
        key = (entry, register)
        if key in self._clobbers:
            return self._clobbers[key]
        self._clobbers[key] = False        # recursion: decided by the other paths
        if self._saves(entry, register):
            return False
        body, opaque = self._body(entry)
        result = (opaque or any(writes(r, register) for r in body)
                  or any(self.clobbers(r.target, register) for r in body if r.flow == "call"))
        self._clobbers[key] = result
        return result


class _Walk:
    """One query: memo, budget and the call depth."""

    def __init__(self, index: CodeIndex, call_depth: int, budget: int, limit: int):
        self.index = index
        self.call_depth = call_depth
        self.budget = budget
        self.limit = limit
        self.memo: dict[tuple[int, str, int], frozenset] = {}
        self.active: set[tuple[int, str, int]] = set()

    def join(self, groups) -> frozenset:
        terms = set()
        for group in groups:
            terms |= group
        known = [t for t in terms if t.kind != "unknown"]
        if len(known) > self.limit:
            return frozenset({unknown(f"more than {self.limit} values")})
        return frozenset(terms)

    def before(self, address: int, register: str, depth: int = 0) -> frozenset:
        key = (address, register, depth)
        if key in self.memo:
            return self.memo[key]
        if key in self.active:
            return frozenset({_CYCLE})
        self.budget -= 1
        if self.budget < 0:
            return frozenset({unknown("search budget spent", address)})
        self.active.add(key)
        index = self.index
        groups = []
        fall = index.by_end.get(address)
        if fall is not None and fall.flow in ("sequential", "conditional_branch"):
            groups.append(self.after(fall, register, depth))
        elif fall is not None and fall.flow == "call":
            if index.clobbers(fall.target, register):
                callee = f"${fall.target:06X}" if fall.target is not None else "an indirect target"
                groups.append(frozenset({unknown(f"may be changed by the call to {callee}",
                                                 fall.address)}))
            else:
                groups.append(self.before(fall.address, register, depth))
        for source in index.sources.get(address, ()):
            groups.append(self.after(source, register, depth))
        callers = index.callers.get(address, ())
        if callers:
            if depth >= self.call_depth:
                groups.append(frozenset({unknown("argument of the routine", address)}))
            else:
                for call in callers:
                    groups.append(self.before(call.address, register, depth + 1))
        if address in index.entries:
            groups.append(frozenset({unknown("entry reached through a table, vector or "
                                             "pointer", address)}))
        if not groups:
            groups.append(frozenset({unknown("no known predecessor", address)}))
        result = self.join(groups)
        self.active.discard(key)
        if _CYCLE not in result:
            self.memo[key] = result
        return result

    # Replaying one instruction ------------------------------------------------
    def after(self, record, register: str, depth: int) -> frozenset:
        if record.flow not in ("sequential", "conditional_branch", "unconditional_branch"):
            return frozenset({unknown(f"{record.mnemonic} does not fall through", record.address)})
        if not writes(record, register):
            return self.before(record.address, register, depth)
        return self.transfer(record, register, depth)

    def read(self, record, operand: str, size: str, depth: int) -> frozenset:
        """Terms of the value an operand reads (`size` B/W/L)."""
        here = record.address
        value = _immediate(operand)
        if value is not None:
            return frozenset({const(value & MASKS[size], MASKS[size])})
        if _REGISTER.match(operand):
            source = self.before(here, _canonical(operand), depth)
            if size == "L":
                return source
            return frozenset(const(t.value & MASKS[size], t.mask & MASKS[size])
                             if t.kind == "const" else t for t in source)
        address = self.ea(record, operand, depth, memory=True)
        out = set()
        for t in address:
            if t.kind == "const":
                out.add(self.memory(t.value, size))
            elif t.kind == "address":
                out.add(Term("load", t.value, size=size, disp=t.disp, index=t.index))
            else:
                out.add(t)
        return frozenset(out)

    def memory(self, at: int, size: str) -> Term:
        at &= 0xFFFFFF
        count = SIZES[size]
        data = self.index.data
        if at + count <= len(data) and at < 0x400000:
            return const(int.from_bytes(data[at:at + count], "big"), MASKS[size])
        return Term("load", at, size=size)

    def ea(self, record, operand: str, depth: int, memory: bool = False) -> frozenset:
        """Terms of the address an operand names (LEA/PEA, or a memory read)."""
        here = record.address
        match = _ABSOLUTE.match(operand)
        if match:
            value = int(match.group(1), 16)
            if match.group(2) == "W":
                value = _signed(value, "W")
            return frozenset({const(value)})
        match = _PC.match(operand)
        if match:
            return frozenset({const(int(match.group(1), 16))})
        match = _PC_INDEX.match(operand)
        if match:
            return frozenset({Term("address", int(match.group(1), 16), index=match.group(2))})
        match = _DISPLACEMENT.match(operand) or _INDEXED.match(operand)
        if match:
            disp = int(match.group(2), 16) * (-1 if match.group(1) else 1)
            indexed = match.re is _INDEXED
            base = self.before(here, _canonical(match.group(3)), depth)
            out = set()
            for t in base:
                if t.kind == "const" and t.mask == FULL:
                    out.add(Term("address", t.value, disp=disp, index=match.group(4))
                            if indexed else const(t.value + disp))
                elif t.kind == "unknown":
                    out.add(t)
                else:
                    out.add(_derived(t, "address", here))
            return frozenset(out)
        match = _INDIRECT.match(operand) or _POST.match(operand) or _PRE.match(operand)
        if match and memory:
            base = self.before(here, _canonical(match.group(1)), depth)
            return frozenset(t if t.kind == "unknown" or (t.kind == "const" and t.mask == FULL)
                             else _derived(t, "address", here) for t in base)
        return frozenset({unknown(f"operand {operand}", here)})

    def transfer(self, record, register: str, depth: int) -> frozenset:
        here = record.address
        name, size = _split_mnemonic(record)
        operands = split_operands(record.operands.upper())
        size = size or "L"
        address_register = register.startswith("A")

        def prior() -> frozenset:
            return self.before(here, register, depth)

        if (operands and _canonical(operands[-1]) != register
                and name not in ("EXG", "MOVEM", "LINK") and not name.startswith("DB")):
            return self.step(record, register, operands, size, depth)

        def merge(new: frozenset, width: str) -> frozenset:
            """A byte or word write to a data register keeps the other bits."""
            if address_register or width == "L":
                return frozenset(_extend(t) for t in new) if address_register else new
            mask = MASKS[width]
            out = set()
            for n in new:
                if n.kind != "const":
                    out.add(n)
                    continue
                for p in prior():
                    keep = p.mask & ~mask if p.kind == "const" else 0
                    if p is _CYCLE:
                        keep = 0
                    out.add(const((p.value if p.kind == "const" else 0) & keep | n.value & mask,
                                  keep | mask))
            return frozenset(out)

        def _extend(t: Term) -> Term:
            if t.kind == "const" and size == "W":
                return const(_signed(t.value, "W"))
            return t

        if name == "MOVEQ":
            return frozenset({const(_signed(_immediate(operands[0]) or 0, "B"))})
        if name in ("MOVE", "MOVEA") and len(operands) == 2:
            return merge(self.read(record, operands[0], size, depth), size)
        if name == "LEA" and len(operands) == 2:
            return self.ea(record, operands[0], depth)
        if name == "CLR" and len(operands) == 1:
            return merge(frozenset({const(0, MASKS[size])}), size)
        if name == "SWAP" and len(operands) == 1:
            return frozenset(const(((t.value << 16) | (t.value >> 16)) & FULL,
                                   ((t.mask << 16) | (t.mask >> 16)) & FULL)
                             if t.kind == "const" else _derived(t, "SWAP", here)
                             for t in prior())
        if name == "EXT" and len(operands) == 1:
            source = "B" if size == "W" else "W"
            width = MASKS[source]
            return frozenset(const(_signed(t.value, source), MASKS[size])
                             if t.kind == "const" and t.mask & width == width
                             else _derived(t, "EXT", here) for t in prior())
        if name in ("ADD", "ADDA", "ADDQ", "ADDI", "SUB", "SUBA", "SUBQ", "SUBI",
                    "AND", "ANDI", "OR", "ORI", "EOR", "EORI", "LSL", "LSR", "ASL",
                    "ASR") and len(operands) == 2:
            return self.arithmetic(record, name, size, operands, register, depth, merge)
        return frozenset({unknown(f"set by {record.mnemonic} {record.operands}", here)})

    def step(self, record, register, operands, size, depth) -> frozenset:
        """`register` moved by (An)+ or -(An): a constant moves by the size."""
        here = record.address
        delta = 0
        for operand in operands:
            post, pre = _POST.match(operand), _PRE.match(operand)
            if post and _canonical(post.group(1)) == register:
                delta += SIZES[size]
            elif pre and _canonical(pre.group(1)) == register:
                delta -= SIZES[size]
        out = set()
        for t in self.before(here, register, depth):
            if t.kind == "const" and t.mask == FULL and delta:
                out.add(const(t.value + delta))
            elif t is _CYCLE:
                out.add(unknown("changes around a loop", here))
            else:
                out.add(_derived(t, f"stepped by {record.mnemonic} {record.operands}", here))
        return frozenset(out)

    def arithmetic(self, record, name, size, operands, register, depth, merge) -> frozenset:
        here = record.address
        address_register = register.startswith("A")
        width = "L" if address_register else size
        mask = MASKS[width]
        source = self.read(record, operands[0], size, depth)
        if address_register and size == "W":
            source = frozenset(const(_signed(t.value, "W")) if t.kind == "const" else t
                               for t in source)
        destination = self.before(here, register, depth)
        out = set()
        for d in destination:
            for s in source:
                if d.kind == "const" and s.kind == "const" and d.mask & mask == mask \
                        and s.mask & MASKS[size] == MASKS[size]:
                    out.add(const(_apply(name, d.value, s.value, width), mask))
                elif (name == "ADDA" and size == "W" and d.kind == "const" and d.mask == FULL
                      and s.kind == "load" and s.size == "W"):
                    out.add(Term("offset", s.value, disp=s.disp, index=s.index, base=d.value))
                elif d is _CYCLE or s is _CYCLE:
                    out.add(unknown("changes around a loop", here))
                else:
                    out.add(_derived(d, f"computed by {record.mnemonic} {record.operands}", here))
        return merge(frozenset(out), width) if not address_register else frozenset(out)


def _apply(name: str, left: int, right: int, width: str) -> int:
    mask = MASKS[width]
    if name.startswith("ADD"):
        return (left + right) & mask
    if name.startswith("SUB"):
        return (left - right) & mask
    if name.startswith("AND"):
        return left & right
    if name.startswith("OR"):
        return left | right
    if name.startswith("EOR"):
        return left ^ right
    count = right & 63
    if name in ("LSL", "ASL"):
        return (left << count) & mask
    if name == "LSR":
        return (left & mask) >> count
    return (_signed(left, width) >> count) & mask        # ASR


def register_values(index: CodeIndex, address: int, register: str, *, call_depth: int = 2,
                    budget: int = 20000, limit: int = 32) -> list[Term]:
    """The terms `register` may hold when the instruction at `address` runs."""
    walk = _Walk(index, call_depth, budget, limit)
    terms = walk.before(address, _canonical(register)) - {_CYCLE}
    if not terms:
        return [unknown("only reached around a loop", address)]
    return sorted(terms, key=_order)


def _order(term: Term):
    return ({"const": 0, "load": 1, "offset": 2, "address": 3}.get(term.kind, 4),
            term.value, term.disp, term.index, term.at or 0, term.reason)


def call_sites(index: CodeIndex, target: int) -> list:
    """Every call and every branch to `target`, in address order."""
    sites = list(index.callers.get(target, ()))
    sites += [r for r in index.sources.get(target, ()) if r.flow == "unconditional_branch"]
    return sorted(sites, key=lambda r: r.address)


def call_arguments(index: CodeIndex, target: int, registers=("A0",), **options) -> list[dict]:
    """For every call to `target`: the terms of each register at the call."""
    out = []
    for site in call_sites(index, target):
        values = {_canonical(reg): register_values(index, site.address, reg, **options)
                  for reg in registers}
        out.append({"at": site.address, "instruction": f"{site.mnemonic} {site.operands}".strip(),
                    "values": values})
    return out
