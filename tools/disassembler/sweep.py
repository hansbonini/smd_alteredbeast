"""Recursive-descent sweep for the disassembler.

Follows control flow from a set of entry points instead of decoding linearly.
Flow comes from each record's `flow` and `target` fields, never from the
printed text, so bit instructions (`BTST`, `BCLR` ...) are not mistaken for
branches and Z80 `jp`/`jr`/`call`/`rst` targets are followed.

The 68000 path decodes in strict mode: a word that is not a valid, canonical
instruction ends the path and is reported in `invalid`, which is the main
signal that a path ran into data.

With `jump_tables` (68000 only) an indexed `JMP`/`JSR t(PC,Dn)` is resolved
in the two shapes compilers and hand-written code use:

* **branch table** - `t` holds consecutive `BRA`/`JMP` instructions: they are
  decoded as code while each one is an unconditional branch with a target;
* **offset table** - the previous instruction is `MOVE.W t(PC,Dn),Dn` with the
  same base: `t` holds signed words relative to `t`; entries are read while
  each target is even, inside the image, outside the table, and the table has
  not reached the lowest target found;
* **register offset table** - `LEA t(PC),An` then `MOVE.W d(An,Dx.W),Dx`,
  `ADDA Dx,An`, `JMP (An)`: the same word table, relative to `t`;
* **dispatcher table** - after the worklist empties, every `LEA t(PC),An` is
  followed along its straight-line path (through `BRA`/`JMP`/`BSR`/`JSR`
  with a fixed target, so into a shared dispatcher routine) to `MOVE.W (An,Dx.W),Dx` +
  `JMP d(An,Dx.W)` or `ADDA.W (An,Dx.W),An` + `JMP (An)`, with no write to An
  on the way; `t` is then a word table relative to `t + d`. The sweep repeats
  until no new table appears;
* **branch table dispatcher** - every `LEA t,An` (absolute or PC-relative) is
  followed, through conditional branches both ways and `BRA`/`JMP`, to a
  `JMP (An,Dx.W)` with no write to An on the way; when `t` holds consecutive
  `BRA`/`JMP` instructions it is a branch table;
* **load-and-jump tails** - the word loaded by `MOVE.W t(PC,Dx.W),Dy` or by
  the dispatcher load may be used as `JMP b(PC,Dy.W)` (relative to `b`),
  `[EXT.L Dy] ADDA Dy,An / JMP (An)` (relative to the table register) or
  `MOVEA Dy,Am / JMP (Am)` (an absolute 16-bit address, kind "absolute");
* **pointer table** - `MOVE.L t(PC,Dx.W),Dy / MOVEA.L Dy,An` or
  `MOVEA.L t(PC,Dx.W),An`, then `JMP (An)` or `JSR (An)`: `t` holds absolute
  long addresses (kind "pointer"); entries are read while each target is
  even, inside the image and outside the table, and the table has not
  reached the lowest target found. A long load not followed by a jump
  through it is data, not a table.

In absolute tables (word or long) an entry of 0 is an unused slot: it is
skipped, the table goes on, and trailing unused slots are not part of it
(`slots` then lists the address of each target's entry).

A table ends before any address already decoded as code or referenced by an
operand, so two adjacent tables are not read as one. When a path later
reaches an address inside a resolved table, or an entry's target starts
inside another instruction or does not decode, the table is cut there and the
sweep starts again; tables only shrink, so this converges.

Resolved tables are reported in `tables` and are no longer `indirect`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .api import _decode_one, select_backend

_FALLS_THROUGH = {"sequential", "call", "conditional_branch",
                  "conditional_return"}
_FOLLOWS_TARGET = {"call", "conditional_branch", "unconditional_branch"}
_PC_INDEXED = re.compile(r"^\$([0-9A-F]+)\(PC,D[0-7]\.[WL]\)", re.IGNORECASE)
_MAX_TABLE = 256
_REG_INDIRECT = re.compile(r"^\((A[0-7])\)$", re.IGNORECASE)
_LEA_PC = re.compile(r"^\$([0-9A-F]+)\(PC\),(A[0-7])$", re.IGNORECASE)
_LEA_ANY = re.compile(r"^(?:\(\$([0-9A-F]+)\)\.[WL]|\$([0-9A-F]+)\(PC\)),(A[0-7])$", re.IGNORECASE)
_TABLE_LOAD = re.compile(r"^(-?\$[0-9A-F]+)?\((A[0-7]),(D[0-7])\.W\),(D[0-7]|A[0-7])$", re.IGNORECASE)
_TABLE_JUMP = re.compile(r"^(-?\$[0-9A-F]+)?\((A[0-7]),(D[0-7])\.W\)$", re.IGNORECASE)
# 68000 index is a word: the table loads, jumps and offsets are 16 bits.
_PC_LOAD = re.compile(r"^\$([0-9A-F]+)\(PC,D[0-7]\.W\),(D[0-7])$", re.IGNORECASE)
_PC_JUMP = re.compile(r"^\$([0-9A-F]+)\(PC,(D[0-7])\.W\)$", re.IGNORECASE)
_OPERAND_ADDRESS = re.compile(r"(?<![#\w])\$([0-9A-F]{8})")
_PC_LONG_LOAD = re.compile(r"^\$([0-9A-F]+)\(PC,D[0-7]\.W\),([DA][0-7])$", re.IGNORECASE)
_INDEXED_LOAD = re.compile(r"^-?\$[0-9A-F]+\((A[0-7]),(D[0-7])\.W\),(D[0-7])$", re.IGNORECASE)


@dataclass
class SweepResult:
    records: list = field(default_factory=list)
    visited: set = field(default_factory=set)
    invalid: set = field(default_factory=set)        # path ended on data
    indirect: set = field(default_factory=set)       # JMP (A0), jp (hl) ...
    conflicts: set = field(default_factory=set)      # starts inside another instruction
    outside: set = field(default_factory=set)        # targets outside the image
    truncated: bool = False                          # max_instructions reached
    tables: dict = field(default_factory=dict)       # jmp address -> resolved table

    def code_ranges(self) -> list[tuple[int, int]]:
        """Merged (start, end) address ranges covered by decoded instructions."""
        spans = sorted((r.address, r.address + r.length) for r in self.records)
        merged: list[list[int]] = []
        for start, end in spans:
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        return [tuple(span) for span in merged]


def _indexed_base(record):
    """Base of `JMP/JSR t(PC,Dn)`, or None."""
    if record.mnemonic.upper() not in ("JMP", "JSR"):
        return None
    match = _PC_INDEXED.match(record.operands.strip())
    return int(match.group(1), 16) if match else None


def _offset_table(data, base, base_addr, relative=None, stops=(), absolute=None,
                  max_length=None):
    """Targets of a word offset table at `base` (an address), see module doc.

    Each target is `relative + word` (`relative` defaults to `base`). Reading
    ends at an invalid entry, at the lowest target, or at an address in
    `stops` (known code or a referenced address) other than `base`. With
    `absolute` "W" each word is the target, sign-extended; with "L" the
    target is `relative` (the proven high word, shifted) plus the word.
    """
    relative = base if relative is None else relative
    targets, slots, limit, index = [], [], None, 0
    while index < _MAX_TABLE:
        entry = base + 2 * index
        if limit is not None and entry >= limit:
            break
        if max_length is not None and 2 * index >= max_length:
            break
        if index and entry != relative and (entry in stops or entry + 1 in stops):
            break
        offset = entry - base_addr
        if offset < 0 or offset + 2 > len(data):
            break
        value = int.from_bytes(data[offset:offset + 2], "big", signed=absolute != "L")
        target = value if absolute == "W" else relative + value
        if absolute and target == 0:           # an unused slot
            index += 1
            continue
        if target & 1 or not base_addr <= target < base_addr + len(data):
            break
        if base <= target < entry + 2:
            break
        targets.append(target)
        slots.append(entry)
        if target > base:
            limit = target if limit is None else min(limit, target)
        index += 1
    return targets, (slots[-1] + 2 - base if slots else 0), slots


def _pointer_table(data, base, base_addr, stops=(), max_length=None):
    """Targets of a long pointer table at `base`, see module doc."""
    targets, slots, limit, index = [], [], None, 0
    while index < _MAX_TABLE:
        entry = base + 4 * index
        if limit is not None and entry >= limit:
            break
        if max_length is not None and 4 * index >= max_length:
            break
        if index and any(entry + k in stops for k in range(4)):
            break
        offset = entry - base_addr
        if offset < 0 or offset + 4 > len(data):
            break
        target = int.from_bytes(data[offset:offset + 4], "big")
        if target == 0:                        # an unused slot
            index += 1
            continue
        if target & 1 or not base_addr <= target < base_addr + len(data):
            break
        if base <= target < entry + 4:
            break
        targets.append(target)
        slots.append(entry)
        if target > base:
            limit = target if limit is None else min(limit, target)
        index += 1
    return targets, (slots[-1] + 4 - base if slots else 0), slots


def _pointer_jump(load, by_start):
    """Address of the `JMP/JSR (An)` through the long loaded by `load`.

    `load` is `MOVE.L t(PC,Dx.W),Dy` (then `MOVEA.L Dy,An`) or
    `MOVEA.L t(PC,Dx.W),An`. Returns None when the next instructions are
    anything else, "pending" when they are not decoded yet.
    """
    dest = load.operands.rsplit(",", 1)[-1].strip().upper()
    step = by_start.get(load.address + load.length)
    if step is None:
        return "pending"
    register = dest
    if dest.startswith("D"):
        ops = step.operands.strip().upper()
        if step.mnemonic.upper() != "MOVEA.L" or not ops.startswith(dest + ","):
            return None
        register = ops.split(",", 1)[1]
        step = by_start.get(step.address + step.length)
        if step is None:
            return "pending"
    if (step.mnemonic.upper() in ("JMP", "JSR")
            and step.operands.strip().upper() == f"({register})"):
        return step.address
    return None


def _branch_table(data, base, base_addr, strict):
    """(entry addresses, targets) of consecutive unconditional branches."""
    entries, targets, address = [], [], base
    while len(entries) < _MAX_TABLE:
        offset = address - base_addr
        if offset < 0 or offset >= len(data):
            break
        one = _decode_one(data, offset, address, "m68k", strict)
        if one is None:
            break
        record = one[0]
        if ("undecodable" in record.flags or record.flow != "unconditional_branch"
                or record.target is None):
            break
        entries.append(address)
        targets.append(record.target)
        address += record.length
    return entries, targets


def _blocked(address, ranges):
    return any(start <= address < end for start, end in ranges)


def sweep_detailed(data, entries, *, cpu="m68k", base=0, max_instructions=200000,
                   data_ranges=(), zero_run_is_data=True, strict=True,
                   jump_tables=True):
    """Trace code from `entries` and return a SweepResult.

    `base` is the address of data[0] (a Z80 blob loaded at $0000 has base 0
    even when it sits elsewhere in the ROM). `data_ranges` are (start, end)
    address ranges that are never decoded, for example the data-only bytes of
    a CDL map. With `zero_run_is_data`, a path that reaches four zero bytes
    stops there: `ORI.B #0,D0` is legal but in practice it is padding.
    """
    limits = {}                      # table base -> maximum length in bytes
    for _ in range(64):
        result, blocked = _sweep_pass(data, entries, cpu, base, max_instructions,
                                      data_ranges, zero_run_is_data, strict,
                                      jump_tables, limits)
        changed = False
        interior = {a for r in result.records for a in range(r.address + 1, r.address + r.length)}
        for table in result.tables.values():
            if table["kind"] == "branch":
                continue
            step = 4 if table["kind"] == "pointer" else 2
            start, end = table["base"], table["base"] + table["length"]
            cut = min((a for a in blocked if start < a < end), default=None)
            for index, target in enumerate(table["targets"]):
                # an entry past the real end points into an instruction or data
                if target in result.conflicts or target in result.invalid or target in interior:
                    entry = table["slots"][index] if "slots" in table else start + step * index
                    cut = entry if cut is None else min(cut, entry)
                    break
            if cut is not None:
                length = (cut - start) // step * step
                if limits.get(start, end - start) > length:
                    limits[start] = length
                    changed = True
        if not changed:
            break
    return result


def _sweep_pass(data, entries, cpu, base, max_instructions, data_ranges,
                zero_run_is_data, strict, jump_tables, limits):
    """One sweep. Returns (result, addresses a path reached inside a table)."""
    backend = select_backend(cpu)
    mask = 0xFFFF if backend == "z80" else 0xFFFFFFFF
    result = SweepResult()
    owner = {}                       # byte address -> instruction start
    by_end = {}                      # instruction end -> record
    by_start = {}                    # instruction start -> record
    table_bytes = set()              # offset-table words, never decoded
    blocked = set()                  # paths that ran into a table
    dispatch_jumps = set()           # register jumps resolved through a LEA table
    tried_leas = set()
    tried_dispatchers = set()
    worklist = [int(e[0] if isinstance(e, (tuple, list)) else e) & mask
                for e in entries]
    worklist.reverse()

    def stops():
        found = set(owner)
        for record in result.records:
            for match in _OPERAND_ADDRESS.finditer(record.operands):
                found.add(int(match.group(1), 16))
        return found

    while worklist:
        while worklist:
            if len(result.records) >= max_instructions:
                result.truncated = True
                worklist.clear()
                break
            addr = worklist.pop() & mask
            if addr in result.visited or addr in result.invalid:
                continue
            offset = addr - base
            if offset < 0 or offset >= len(data):
                result.outside.add(addr)
                continue
            if backend == "m68k" and addr & 1:
                result.invalid.add(addr)
                continue
            if addr in owner:
                result.conflicts.add(addr)
                continue
            if addr in table_bytes:
                blocked.add(addr)
                continue
            if _blocked(addr, data_ranges):
                continue
            if zero_run_is_data and data[offset:offset + 4] == b"\x00\x00\x00\x00":
                result.invalid.add(addr)
                continue
            one = _decode_one(data, offset, addr, backend, strict)
            if one is None:
                result.invalid.add(addr)
                continue
            record, _ = one
            if "undecodable" in record.flags:
                result.invalid.add(addr)
                continue
            result.visited.add(addr)
            result.records.append(record)
            by_start[addr] = record
            for index in range(record.length):
                owner.setdefault((addr + index) & mask, addr)
            by_end[(addr + record.length) & mask] = record
            if record.flow in _FALLS_THROUGH:
                worklist.append((addr + record.length) & mask)
            if record.flow in _FOLLOWS_TARGET:
                table = None
                if record.target is None and jump_tables and backend == "m68k":
                    table = _resolve_table(data, base, record, addr, by_end, strict, owner,
                                           limits)
                if table is not None:
                    result.tables[addr] = table
                    if table["kind"] == "offset":
                        table_bytes.update(range(table["base"], table["base"] + table["length"]))
                        worklist.extend(reversed(table["targets"]))
                    else:
                        worklist.extend(reversed(table["entries"]))
                elif record.target is None:
                    if record.flow == "unconditional_branch":
                        result.indirect.add(addr)
                else:
                    worklist.append(record.target & mask)
        if not (jump_tables and backend == "m68k") or result.truncated:
            break
        # Loads from a table followed by a jump through the loaded word:
        # MOVE.W t(PC,Dx.W),Dy and LEA t(PC),An ... MOVE.W d(An,Dx.W),Dy.
        known = None
        sources = None
        for record in sorted(result.records, key=lambda r: r.address):
            if record.address in tried_dispatchers:
                continue
            lea = (_LEA_ANY.match(record.operands.strip())
                   if record.mnemonic.upper() == "LEA" else None)
            jump = _branch_dispatch(record, lea.group(3).upper(), by_start) if lea else None
            if jump == "pending":
                continue
            tried_dispatchers.add(record.address)
            if jump is None:
                continue
            table_base = int(lea.group(1) or lea.group(2), 16)
            entries, targets = _branch_table(data, table_base, base, strict)
            if entries:
                result.tables[record.address] = {
                    "kind": "branch", "base": table_base, "entries": entries,
                    "targets": targets, "dispatch": jump}
                dispatch_jumps.add(jump)
                worklist.extend(reversed(entries))
        for record in sorted(result.records, key=lambda r: r.address):
            if record.address in tried_leas:
                continue
            name = record.mnemonic.upper()
            long_load = (_PC_LONG_LOAD.match(record.operands.strip())
                         if name in ("MOVE.L", "MOVEA.L") else None)
            if long_load:
                jump = _pointer_jump(record, by_start)
                if jump == "pending":
                    continue
                tried_leas.add(record.address)
                if jump is None or jump in result.tables:
                    continue
                table_base = int(long_load.group(1), 16)
                if known is None:
                    known = stops()
                targets, length, slots = _pointer_table(data, table_base, base, known,
                                                        limits.get(table_base))
                if not targets:
                    continue
                result.tables[jump] = {"kind": "pointer", "base": table_base, "length": length,
                                       "targets": targets, "dispatch": jump}
                if len(slots) * 4 != length:
                    result.tables[jump]["slots"] = slots
                dispatch_jumps.add(jump)
                table_bytes.update(range(table_base, table_base + length))
                worklist.extend(reversed(targets))
                continue
            pc_load = _PC_LOAD.match(record.operands.strip()) if name == "MOVE.W" else None
            lea = _LEA_PC.match(record.operands.strip()) if name == "LEA" else None
            if not (pc_load or lea):
                tried_leas.add(record.address)
                continue
            if pc_load:
                table_base = int(pc_load.group(1), 16)
                found = _table_tail(record, by_start)
                if found not in ("pending", None):
                    found = (found[0], 0, found[1])
            else:
                table_base = int(lea.group(1), 16)
                found = _dispatch_after(record, lea.group(2).upper(), by_start)
            if found == "pending":
                continue
            tried_leas.add(record.address)
            if found is None:
                continue
            jump, skip, spec = found
            if pc_load and (jump in result.tables or jump in dispatch_jumps):
                continue
            if spec[0] == "pc":
                relative, absolute = spec[1], None
            elif spec[0] == "abs" and spec[1] == "W":
                relative, absolute = 0, "W"
            elif spec[0] == "abs":
                if sources is None:
                    sources = {}
                    for r in result.records:
                        if r.target is not None and r.flow != "call":
                            sources.setdefault(r.target, []).append(r)
                    opaque = {x for table in result.tables.values() for x in table["targets"]}
                    opaque.update(r.target for r in result.records
                                  if r.target is not None and r.flow == "call")
                high = _high_word(spec[2], spec[3], by_end, sources, opaque)
                if high is None:
                    continue
                relative, absolute = high << 16, "L"
            elif lea and spec[1] == lea.group(2).upper():
                relative, absolute = table_base + spec[2], None
            else:
                continue
            table_base += skip
            while table_base in owner:     # 1-based index: base is still code
                table_base += 2
            if known is None:
                known = stops()
            targets, length, slots = _offset_table(data, table_base, base, relative, known,
                                                   absolute, limits.get(table_base))
            if not targets:
                continue
            key = jump if pc_load else record.address
            result.tables[key] = {"kind": "absolute" if absolute else "offset",
                                  "base": table_base, "length": length,
                                  "targets": targets, "dispatch": jump}
            if len(slots) * 2 != length:
                result.tables[key]["slots"] = slots
            if absolute == "L":
                result.tables[key]["high"] = relative >> 16
            dispatch_jumps.add(jump)
            table_bytes.update(range(table_base, table_base + length))
            worklist.extend(reversed(targets))
    result.indirect -= dispatch_jumps
    result.records.sort(key=lambda r: r.address)
    return result, blocked


def _writes_register(record, reg):
    """True when `record` may change address register `reg`."""
    operands = record.operands.upper()
    if f"({reg})+" in operands or f"-({reg})" in operands:
        return True
    destination = operands.rsplit(",", 1)[-1] if "," in operands else ""
    if record.mnemonic.upper().startswith("MOVEM"):
        return reg in destination or ("-" in destination and destination.startswith("A"))
    if record.mnemonic.upper().startswith("EXG"):
        return reg in operands
    return destination.strip() == reg


_SETS_ALL = ("MOVEQ", "MOVEQ.L", "CLR.L", "MOVE.L")
_BIT = re.compile(r"^#\$([0-9A-F]+),(D[0-7])$", re.IGNORECASE)


def _high_word(load, reg, by_end, sources, opaque, limit=32):
    """High word of `reg` when `load` (MOVE.W ...,reg) runs, or None.

    Works backwards over every predecessor - the instruction that falls
    through and each branch that targets the address - to the instructions
    that set all of `reg` (MOVEQ, CLR.L, MOVE.L #imm), then replays forward:
    byte and word writes keep the high word, SWAP exchanges the halves,
    BSET/BCLR on bits 16-31 change it. Paths must agree. A loop, a call, an
    address reached from a table or an entry point (`opaque`), or any other
    long write to `reg` makes it unknown.
    """
    memo = {}

    def before(address, depth):
        if address in memo:
            return memo[address]
        if depth > limit or address in opaque:
            return (None, None)
        memo[address] = (None, None)          # a cycle reads as unknown
        predecessors = list(sources.get(address, ()))
        fall = by_end.get(address)
        if fall is not None and fall.flow in ("sequential", "conditional_branch"):
            predecessors.append(fall)
        if not predecessors:
            return (None, None)
        states = [after(record, depth + 1) for record in predecessors]
        highs = {s[0] for s in states}
        lows = {s[1] for s in states}
        state = (highs.pop() if len(highs) == 1 else None,
                 lows.pop() if len(lows) == 1 else None)
        memo[address] = state
        return state

    def after(record, depth):
        if record.flow not in ("sequential", "conditional_branch", "unconditional_branch"):
            return (None, None)
        if _sets_all(record, reg):
            value = _immediate(record.operands.strip().upper())
            if record.mnemonic.upper().startswith("MOVEQ"):
                value &= 0xFF
                value = value - 0x100 if value & 0x80 else value
            value &= 0xFFFFFFFF
            return (value >> 16, value & 0xFFFF)
        return _transfer(record, reg, before(record.address, depth))

    return before(load.address, 0)[0]


def _transfer(step, reg, state):
    """(high, low) of `reg` after `step`, given the state before it."""
    high, low = state
    name = step.mnemonic.upper()
    operands = step.operands.strip().upper()
    destination = operands.rsplit(",", 1)[-1]
    if name == "SWAP" and operands == reg:
        return (low, high)
    if name in ("BSET.L", "BCLR.L") and destination == reg:
        bit = _BIT.match(operands)
        if not bit:
            return (None, None)
        number = int(bit.group(1), 16) & 31
        if number < 16:
            return (high, None)
        if high is None:
            return (None, None)
        mask = 1 << (number - 16)
        return ((high | mask) if name == "BSET.L" else (high & ~mask), low)
    if name.startswith("DB") and operands.split(",")[0] == reg:
        return (high, None)
    if name.startswith("EXG") and reg in operands:
        return (None, None)
    if destination == reg:
        if name.endswith((".B", ".W")) and not name.startswith(("MUL", "DIV", "EXT")):
            return (high, None)
        return (None, None)
    return (high, low)


def _sets_all(record, reg):
    name = record.mnemonic.upper()
    operands = record.operands.strip().upper()
    if not operands.endswith("," + reg) and not (name == "CLR.L" and operands == reg):
        return False
    if name == "CLR.L":
        return True
    return name in _SETS_ALL and operands.startswith("#")


def _immediate(operands):
    if not operands.startswith("#"):
        return 0
    text = operands[1:].split(",", 1)[0]
    negative = text.startswith("-")
    value = int(text.lstrip("-").lstrip("$"), 16)
    return -value if negative else value


def _displacement(text):
    if not text:
        return 0
    return -int(text[2:], 16) if text.startswith("-") else int(text[1:], 16)


def _table_tail(load, by_start):
    """How the word loaded by `load` (MOVE.W ...,Dy) is jumped through.

    The jump may be a `JSR` (a call through the table) as well as a `JMP`.
    Returns (jump address, spec) with spec ("reg", An, d) for `JMP d(An,Dy.W)`
    or `[EXT.L Dy] ADDA Dy,An / JMP (An)`, ("pc", base) for `JMP base(PC,Dy.W)`,
    ("abs", size) for `MOVEA.size Dy,Am / JMP (Am)`; None when the next
    instructions are anything else, "pending" when they are not decoded yet.
    """
    dest = load.operands.rsplit(",", 1)[-1].strip().upper()
    if not dest.startswith("D"):
        return None
    step = by_start.get(load.address + load.length)
    if step is None:
        return "pending"
    name, ops = step.mnemonic.upper(), step.operands.strip().upper()
    if name in ("JMP", "JSR"):
        jump = _TABLE_JUMP.match(ops)
        if jump and jump.group(3).upper() == dest:
            return step.address, ("reg", jump.group(2).upper(), _displacement(jump.group(1)))
        jump = _PC_JUMP.match(ops)
        if jump and jump.group(2).upper() == dest:
            return step.address, ("pc", int(jump.group(1), 16))
        return None
    if name == "EXT.L" and ops == dest:
        step = by_start.get(step.address + step.length)
        if step is None:
            return "pending"
        name, ops = step.mnemonic.upper(), step.operands.strip().upper()
        if not name.startswith("ADDA"):
            return None
    if name.startswith(("ADDA.", "MOVEA.")) and ops.startswith(dest + ","):
        register = ops.split(",", 1)[1]
        jump = by_start.get(step.address + step.length)
        if jump is None:
            return "pending"
        if (jump.mnemonic.upper() not in ("JMP", "JSR")
                or jump.operands.strip().upper() != f"({register})"):
            return None
        if name.startswith("ADDA"):
            return jump.address, ("reg", register, 0)
        return jump.address, ("abs", name[-1], load, dest)
    return None


def _branch_dispatch(lea, reg, by_start, limit=48):
    """Address of the `JMP (An,Dx.W)` that `An` reaches unchanged from `lea`.

    Looks down every path that stays inside the routine or jumps on (calls are
    stepped over), at most `limit` instructions. "pending" when nothing is
    found but a path ends at an address not decoded yet.
    """
    paths, seen, pending = [lea.address + lea.length], set(), False
    while paths and len(seen) < limit:
        address = paths.pop(0)
        if address in seen:
            continue
        seen.add(address)
        record = by_start.get(address)
        if record is None:
            pending = True
            continue
        jump = _TABLE_JUMP.match(record.operands.strip())
        if (record.mnemonic.upper() == "JMP" and jump and jump.group(2).upper() == reg
                and _displacement(jump.group(1)) == 0):
            return record.address
        if _writes_register(record, reg):
            continue
        if record.flow in ("sequential", "conditional_branch", "call"):
            paths.append(record.address + record.length)
        if (record.flow in ("conditional_branch", "unconditional_branch")
                and record.target is not None):
            paths.append(record.target)
    return "pending" if pending else None


def _dispatch_after(lea, reg, by_start, limit=16):
    """(jump address, table skip, spec) of the dispatch reached from `lea`.

    Follows the straight-line path from `lea` (through BRA/JMP/BSR/JSR with a
    fixed target) to the first word load through `reg`. Returns "pending" when the
    path reaches an address not decoded yet, None when `reg` is overwritten
    or the load is not followed by a jump through the loaded word.
    """
    address = lea.address + lea.length
    for _ in range(limit):
        record = by_start.get(address)
        if record is None:
            return "pending"
        name = record.mnemonic.upper()
        load = _TABLE_LOAD.match(record.operands.strip())
        if name == "MOVE.W" and load and load.group(2).upper() == reg:
            tail = _table_tail(record, by_start)
            if tail in ("pending", None):
                return tail
            return tail[0], max(_displacement(load.group(1)), 0), tail[1]
        if (name == "ADDA.W" and load and load.group(2).upper() == reg
                and load.group(4).upper() == reg and _displacement(load.group(1)) == 0):
            jump = by_start.get(record.address + record.length)
            if jump is None:
                return "pending"
            if (jump.mnemonic.upper() in ("JMP", "JSR")
                    and jump.operands.strip().upper() == f"({reg})"):
                return jump.address, 0, ("reg", reg, 0)
            return None
        if _writes_register(record, reg):
            return None
        if record.flow in ("sequential", "conditional_branch"):
            address = record.address + record.length
        elif record.flow in ("unconditional_branch", "call") and record.target is not None:
            address = record.target     # a called dispatcher receives An too
        else:
            return None
    return None


def _register_table_base(record, address, by_end):
    """Base `t` of `LEA t(PC),An / MOVE.W d(An,Dx.W),Dx / ADDA Dx,An / JMP (An)`."""
    jump = _REG_INDIRECT.match(record.operands.strip())
    if record.mnemonic.upper() not in ("JMP", "JSR") or not jump:
        return None
    reg = jump.group(1).upper()
    adda = by_end.get(address)
    if adda is None or not adda.mnemonic.upper().startswith("ADDA"):
        return None
    source, _, dest = adda.operands.upper().partition(",")
    load = by_end.get(adda.address)
    if dest != reg or load is None or load.mnemonic.upper() != "MOVE.W":
        return None
    match = _INDEXED_LOAD.match(load.operands.strip())
    if not match or match.group(1).upper() != reg or match.group(3).upper() != source:
        return None
    previous = by_end.get(load.address)
    for _ in range(4):
        if previous is None:
            return None
        lea = _LEA_PC.match(previous.operands.strip())
        if previous.mnemonic.upper() == "LEA" and lea and lea.group(2).upper() == reg:
            return int(lea.group(1), 16)
        if previous.operands.upper().endswith(reg) or previous.flow != "sequential":
            return None
        previous = by_end.get(previous.address)
    return None


def _resolve_table(data, base_addr, record, address, by_end, strict, owner=(), limits=None):
    limits = limits or {}
    previous = by_end.get(address)
    base = _indexed_base(record)
    if base is None:
        base = _register_table_base(record, address, by_end)
        if base is None:
            return None
        targets, length, _ = _offset_table(data, base, base_addr, stops=owner,
                                        max_length=limits.get(base))
        if targets:
            return {"kind": "offset", "base": base, "length": length, "targets": targets}
        return None
    if (previous is not None and previous.mnemonic.upper() == "MOVE.W"
            and _PC_INDEXED.match(previous.operands.strip())
            and int(_PC_INDEXED.match(previous.operands.strip()).group(1), 16) == base):
        targets, length, _ = _offset_table(data, base, base_addr, stops=owner,
                                        max_length=limits.get(base))
        if targets:
            return {"kind": "offset", "base": base, "length": length, "targets": targets}
        return None
    entries, targets = _branch_table(data, base, base_addr, strict)
    if entries:
        return {"kind": "branch", "base": base, "entries": entries, "targets": targets}
    return None


def sweep(data, entries, *, cpu="m68k", max_instructions=200000, base=0,
          data_ranges=(), zero_run_is_data=True, strict=True):
    """Compatibility wrapper: return (records sorted by address, visited set)."""
    result = sweep_detailed(data, entries, cpu=cpu, base=base,
                            max_instructions=max_instructions,
                            data_ranges=data_ranges,
                            zero_run_is_data=zero_run_is_data, strict=strict)
    return result.records, result.visited


def m68k_vector_entries(data):
    """Entry points from the 68000 vector table: reset PC plus every vector
    (bus error .. TRAP #15, level 1-7 interrupts) that points inside the image
    at an even address."""
    entries = []
    for index in range(1, 64):
        if index * 4 + 4 > len(data):
            break
        target = int.from_bytes(data[index * 4:index * 4 + 4], "big")
        if 0x200 <= target < len(data) and not target & 1 and target not in entries:
            entries.append(target)
    return entries
