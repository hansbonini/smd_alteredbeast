"""Probes over the CPU hook: who reads the ROM, and what a routine receives.

`RomReadLog` pairs every 68000 data read inside the ROM with the instruction
that made it. The execution event comes before each instruction, so the last
one seen is the reader. Reads are grouped per (reader PC, width) into runs of
consecutive addresses (`segacode-romreads/1`): a decoder that walks a stream
shows as one run from the stream start, a table lookup as a few short runs.
`spans` joins the runs of every reader: a stream read by the several
instructions of a decoder is one span, listing those instructions. Readers in
`ignore` (a checksum loop reads the whole ROM) are not logged.

`EntryLog` stops at the first instruction of chosen routines and keeps the
68000 registers there, plus the return address at (A7) (`segacode-entries/1`):
which pointer A0 held on each call to a decoder, from which call site.

`CallCapture` follows each call of chosen routines from entry to return (the
instruction at the return address, with A7 back above the return address)
and keeps a source and a destination register at both ends plus the work RAM
bytes between the two destination values (`segacode-calls/1`): what a
decoder read and what it wrote, to compare with a codec. A routine that
restores its destination register leaves no range: then the whole work RAM
is kept (68000 byte order) at the return, for the comparison to slice.

`VdpDmaLog` follows the 68000's writes to the VDP control port ($C00004 or
$C00006): register writes keep registers 1 and 19-23, and an address command
with CD5 set starts a DMA. A 68000-to-VDP transfer (register 23 bit 7 clear,
register 1 bit 4 set) is logged with its source, length, target (VRAM, CRAM
or VSRAM) and the PC that wrote the command (`segacode-dma/1`). A DMA from
the ROM never shows up as a 68000 read, so this is how uncompressed graphics
streamed to VRAM are found.

All of them only observe; none changes what the core runs. Limits: a VDP DMA
from the ROM is not a 68000 read and is not seen; the reads an exception
makes (vector fetch) are charged to the instruction it interrupted.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Iterable

from .libretro import HOOK_M68K_E, HOOK_M68K_R, HOOK_M68K_W, M68K_REGISTERS, HookEvent, LibretroCore

READS_FORMAT = "segacode-romreads/1"
CALLS_FORMAT = "segacode-calls/1"
DMA_FORMAT = "segacode-dma/1"
DMA_TARGETS = {1: "vram", 3: "cram", 5: "vsram"}
ENTRIES_FORMAT = "segacode-entries/1"


def _hex(value: int) -> str:
    return f"0x{value:06X}"


class RomReadLog:
    """68000 reads of ROM bytes, grouped by the instruction that read them."""

    def __init__(self, rom_size: int, ranges: Iterable[tuple[int, int]] = (),
                 ignore: Iterable[int] = ()) -> None:
        self.rom_size = rom_size
        self.ranges = sorted(ranges)
        self.ignore = {pc & 0xFFFFFF for pc in ignore}
        self.pc = None
        self.reads: dict[tuple[int, int], Counter[int]] = {}
        self.first: dict[tuple[int, int], int] = {}

    def _wanted(self, address: int) -> bool:
        if address >= self.rom_size:
            return False
        return not self.ranges or any(lo <= address < hi for lo, hi in self.ranges)

    def __call__(self, event: HookEvent) -> None:
        if event.kind == HOOK_M68K_E:
            self.pc = event.address & 0xFFFFFF
        elif event.kind == HOOK_M68K_R and self.pc is not None and self.pc not in self.ignore:
            address = event.address & 0xFFFFFF
            if self._wanted(address):
                key = (self.pc, max(1, event.width))
                self.reads.setdefault(key, Counter())[address] += 1
                self.first.setdefault(key, event.frame)

    def runs(self, key: tuple[int, int]) -> list[tuple[int, int, int]]:
        """(start, end, reads) of the consecutive accesses of one reader; an
        access of width w at a covers a..a+w."""
        out: list[list[int]] = []
        width = key[1]
        for address, count in sorted(self.reads[key].items()):
            if out and address <= out[-1][1]:
                out[-1][1] = max(out[-1][1], address + width)
                out[-1][2] += count
            else:
                out.append([address, address + width, count])
        return [tuple(run) for run in out]

    def spans(self) -> list[tuple[int, int, list[int]]]:
        """(start, end, reader PCs) of the bytes read, joined across readers."""
        pieces = sorted((a, b, key[0]) for key in self.reads for a, b, _ in self.runs(key))
        out: list[list] = []
        for start, end, pc in pieces:
            if out and start <= out[-1][1]:
                out[-1][1] = max(out[-1][1], end)
                out[-1][2].add(pc)
            else:
                out.append([start, end, {pc}])
        return [(a, b, sorted(pcs)) for a, b, pcs in out]

    def to_dict(self) -> dict:
        readers = []
        for key in sorted(self.reads):
            runs = self.runs(key)
            readers.append({
                "pc": _hex(key[0]), "width": key[1], "first_frame": self.first[key],
                "reads": sum(r[2] for r in runs), "bytes": sum(r[1] - r[0] for r in runs),
                "runs": [[_hex(a), _hex(b), n] for a, b, n in runs],
            })
        return {"format": READS_FORMAT, "rom_size": self.rom_size,
                "ranges": [[_hex(a), _hex(b)] for a, b in self.ranges],
                "ignored": [_hex(pc) for pc in sorted(self.ignore)],
                "spans": [[_hex(a), _hex(b), [_hex(pc) for pc in pcs]]
                          for a, b, pcs in self.spans()],
                "readers": readers}

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=1) + "\n", encoding="utf-8")


@dataclass
class EntryHits:
    count: int = 0
    kept: list = field(default_factory=list)
    values: dict[str, Counter] = field(default_factory=dict)
    callers: Counter = field(default_factory=Counter)


class EntryLog:
    """68000 registers at the first instruction of chosen routines.

    `limit` hits are kept in full per routine; every hit counts in the
    per-register value histograms (at most `distinct` values each, the rest
    counted as "other") and in the caller histogram (the long at (A7), the
    return address, when A7 points into work RAM).
    """

    def __init__(self, core: LibretroCore, entries: Iterable[int], limit: int = 256,
                 distinct: int = 64) -> None:
        if not core.has_registers:
            core.registers()          # raises: the core needs the register export
        self.core = core
        self.entries = {address & 0xFFFFFF: EntryHits() for address in entries}
        self.limit = limit
        self.distinct = distinct

    def __call__(self, event: HookEvent) -> None:
        if event.kind != HOOK_M68K_E:
            return
        hits = self.entries.get(event.address & 0xFFFFFF)
        if hits is None:
            return
        regs = self.core.registers()
        stack = regs["A7"] & 0xFFFFFF
        caller = self.core.read_ram(stack, 4) & 0xFFFFFF if stack >= 0xFF0000 else None
        hits.count += 1
        if caller is not None:
            hits.callers[caller] += 1
        for name in M68K_REGISTERS[:16]:
            histogram = hits.values.setdefault(name, Counter())
            value = regs[name]
            if value in histogram or len(histogram) < self.distinct:
                histogram[value] += 1
            else:
                histogram["other"] += 1
        if len(hits.kept) < self.limit:
            hits.kept.append({"frame": event.frame, "return": None if caller is None
                              else _hex(caller),
                              **{name: f"0x{regs[name]:08X}" for name in M68K_REGISTERS}})

    def to_dict(self) -> dict:
        out = {}
        for address, hits in sorted(self.entries.items()):
            out[_hex(address)] = {
                "hits": hits.count,
                "callers": {_hex(a): n for a, n in sorted(hits.callers.items())},
                "values": {name: {(k if k == "other" else f"0x{k:08X}"): n
                                  for k, n in sorted(histogram.items(), key=_value_order)}
                           for name, histogram in hits.values.items()},
                "kept": hits.kept,
            }
        return {"format": ENTRIES_FORMAT, "limit": self.limit, "entries": out}

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=1) + "\n", encoding="utf-8")


def _value_order(item):
    key = item[0]
    return (1, 0) if key == "other" else (0, key)


def work_ram(core: LibretroCore) -> bytes:
    """The 64 KB of 68000 work RAM in 68000 byte order (the core keeps each
    word in host order)."""
    raw = core.memory()
    out = bytearray(len(raw))
    out[0::2], out[1::2] = raw[1::2], raw[0::2]
    return bytes(out)


@dataclass
class Call:
    routine: int
    frame: int
    caller: int
    source: int
    destination: int
    source_end: int | None = None
    destination_end: int | None = None
    output: bytes | None = None       # work RAM between the destination values
    ram: bytes | None = None          # all work RAM at return, when there is no range
    extra: dict = field(default_factory=dict)   # more registers, at entry

    def to_dict(self) -> dict:
        from tools.common import sha1

        out = {"routine": _hex(self.routine), "frame": self.frame, "return": _hex(self.caller),
               "source": f"0x{self.source:08X}", "destination": f"0x{self.destination:08X}"}
        out.update({name: f"0x{value:08X}" for name, value in self.extra.items()})
        if self.source_end is not None:
            out.update(source_end=f"0x{self.source_end:08X}",
                       destination_end=f"0x{self.destination_end:08X}")
        if self.output is not None:
            out.update(output_size=len(self.output), output_sha1=sha1(self.output, upper=False))
        elif self.ram is not None:
            out["ram_at_return"] = True
        return out


class CallCapture:
    """A source and a destination register of each call to chosen routines, at
    entry and at return, and the work RAM written between the two destination
    values (when both lie in $FF0000-$FFFFFF and the destination moved up)."""

    def __init__(self, core: LibretroCore, routines: Iterable[int], source: str = "A0",
                 destination: str = "A1", limit: int = 1024, extra: Iterable[str] = ()) -> None:
        if not core.has_registers:
            core.registers()
        self.extra = tuple(extra)
        for name in (source, destination, *self.extra):
            if name not in M68K_REGISTERS[:16]:
                raise ValueError(f"not a 68000 data or address register: {name}")
        self.core = core
        self.routines = {address & 0xFFFFFF for address in routines}
        self.source, self.destination = source, destination
        self.limit = limit
        self.calls: list[Call] = []
        self.open: dict[tuple[int, int], Call] = {}     # (return address, A7 after RTS)
        self.dropped = 0

    def __call__(self, event: HookEvent) -> None:
        if event.kind != HOOK_M68K_E:
            return
        pc = event.address & 0xFFFFFF
        if self.open:
            regs = None
            for (ret, stack), call in list(self.open.items()):
                if ret != pc:
                    continue
                regs = regs or self.core.registers()
                if regs["A7"] & 0xFFFFFF == stack:
                    del self.open[(ret, stack)]
                    self._close(call, regs)
        if pc in self.routines:
            regs = self.core.registers()
            stack = regs["A7"] & 0xFFFFFF
            if stack < 0xFF0000:
                return
            caller = self.core.read_ram(stack, 4) & 0xFFFFFF
            if len(self.calls) >= self.limit:
                self.dropped += 1
                return
            call = Call(pc, event.frame, caller, regs[self.source], regs[self.destination],
                        extra={name: regs[name] for name in self.extra})
            self.calls.append(call)
            self.open[(caller, (stack + 4) & 0xFFFFFF)] = call

    def _close(self, call: Call, regs: dict) -> None:
        call.source_end, call.destination_end = regs[self.source], regs[self.destination]
        start, end = call.destination & 0xFFFFFF, call.destination_end & 0xFFFFFF
        if 0xFF0000 <= start < end <= 0x1000000:
            call.output = bytes(self.core.read_ram(start + i, 1) for i in range(end - start))
        elif 0xFF0000 <= start and end == start:
            call.ram = work_ram(self.core)

    def to_dict(self) -> dict:
        return {"format": CALLS_FORMAT, "source": self.source, "destination": self.destination,
                "limit": self.limit, "dropped": self.dropped,
                "unfinished": len(self.open), "calls": [c.to_dict() for c in self.calls]}

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=1) + "\n", encoding="utf-8")


class VdpDmaLog:
    """68000-to-VDP DMA transfers, rebuilt from the control port writes."""

    def __init__(self, rom_size: int) -> None:
        self.rom_size = rom_size
        self.regs = [0] * 24
        self.pending: int | None = None
        self.pc = None
        self.transfers: dict[tuple, list] = {}     # (source, length, target, pc) -> [count, first]
        self.ignored = 0

    def __call__(self, event: HookEvent) -> None:
        if event.kind == HOOK_M68K_E:
            self.pc = event.address & 0xFFFFFF
            return
        if event.kind != HOOK_M68K_W or (event.address & 0xFFFFFC) != 0xC00004:
            return
        if event.width == 4:
            self._word(event.value >> 16, event.frame)
            self._word(event.value & 0xFFFF, event.frame)
        elif event.width == 2:
            self._word(event.value & 0xFFFF, event.frame)
        else:
            self.ignored += 1

    def _word(self, word: int, frame: int) -> None:
        if self.pending is None:
            if word & 0xC000 == 0x8000:
                register = (word >> 8) & 0x1F
                if register < 24:
                    self.regs[register] = word & 0xFF
                return
            self.pending = word
            return
        first, self.pending = self.pending, None
        code = ((first >> 14) & 3) | ((word >> 2) & 0x3C)
        if not code & 0x20 or not self.regs[1] & 0x10 or self.regs[23] & 0x80:
            return
        source = (((self.regs[23] & 0x7F) << 16) | (self.regs[22] << 8) | self.regs[21]) << 1
        length = ((self.regs[20] << 8) | self.regs[19]) or 0x10000
        target = DMA_TARGETS.get(code & 0x0F, f"code {code & 0x0F:X}")
        address = (first & 0x3FFF) | ((word & 3) << 14)
        key = (source, 2 * length, target, address, self.pc)
        entry = self.transfers.setdefault(key, [0, frame])
        entry[0] += 1

    def from_rom(self):
        return {k: v for k, v in self.transfers.items() if k[0] < self.rom_size}

    def spans(self) -> list[tuple[int, int, list[int]]]:
        """(start, end, PCs) of the ROM bytes sent by DMA, joined."""
        pieces = sorted((src, min(src + n, self.rom_size), pc)
                        for (src, n, _, _, pc) in self.from_rom())
        out: list[list] = []
        for start, end, pc in pieces:
            if out and start <= out[-1][1]:
                out[-1][1] = max(out[-1][1], end)
                out[-1][2].add(pc)
            else:
                out.append([start, end, {pc}])
        return [(a, b, sorted(p for p in pcs if p is not None)) for a, b, pcs in out]

    def to_dict(self) -> dict:
        transfers = [{"source": _hex(src), "bytes": n, "target": target,
                      "address": f"0x{address:04X}", "pc": None if pc is None else _hex(pc),
                      "count": count, "first_frame": first}
                     for (src, n, target, address, pc), (count, first) in sorted(
                         self.transfers.items(), key=lambda item: (item[0][0], item[0][2:]))]
        return {"format": DMA_FORMAT, "rom_size": self.rom_size,
                "spans": [[_hex(a), _hex(b), [_hex(pc) for pc in pcs]]
                          for a, b, pcs in self.spans()],
                "transfers": transfers}

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=1) + "\n", encoding="utf-8")
