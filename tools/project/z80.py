"""Z80 programs as assembler source.

A ``z80`` asset is the editable form of a region that holds a Z80 program,
stored as it is or compressed: `z80_source` writes the program, `z80_bytes`
assembles an edited one. Code is found by following it from the entries, so
the bytes nothing reaches stay ``db``; every address inside the program is a
label, so code may be added or removed. Options of the asset:

* ``base``: the Z80 address the program is loaded at (default 0);
* ``entries``: addresses of routines only an interrupt or an indirect jump
  reaches (the base is always one);
* ``tables``: ``[address, entries]`` of each table of routine addresses;
* ``pointers``: the same for tables of addresses of data;
* ``numbers``: addresses of the instructions whose word operand falls inside the
  program but is a number (a length, a step), not an address;
* ``fixed``: ``[address, note]`` of what has to stay where it is, such as music
  with absolute addresses. ``ds`` fills the room before it, and the assembler
  refuses code that needs more.
"""

from __future__ import annotations

import re

from tools.assembler import AssemblerError, assemble
from tools.disassembler.sweep import sweep_detailed

from .errors import ProjectError

OPTIONS = ("base", "entries", "tables", "pointers", "numbers", "fixed")
WORD = re.compile(r"(?<![\w$])([0-9][0-9A-F]*)h\b")
RUN = 24                        # equal bytes from which a run is written as ds


def check_options(options: dict) -> None:
    for key, value in options.items():
        if key not in OPTIONS:
            raise ProjectError(f"unknown option {key!r}; a z80 takes {', '.join(OPTIONS)}")
        if key == "base":
            good = type(value) is int
        elif key in ("entries", "numbers"):
            good = isinstance(value, list) and all(type(item) is int for item in value)
        else:
            second = str if key == "fixed" else int
            good = isinstance(value, list) and all(
                isinstance(item, list) and len(item) == 2 and type(item[0]) is int
                and type(item[1]) is second for item in value)
        if not good:
            raise ProjectError(f"option {key} does not have the form the documentation gives")


def _hex(value: int, digits: int = 2) -> str:
    return f"${value:0{digits}X}"


class _Program:
    def __init__(self, data: bytes, options: dict) -> None:
        self.data, self.base = data, options.get("base", 0)
        self.end = self.base + len(data)
        self.numbers = set(options.get("numbers", []))
        self.fixed = dict(options.get("fixed", []))
        self.words: dict[int, int] = {}                 # address of a table word -> target
        routines = [self.base, *options.get("entries", [])]
        for kind in ("tables", "pointers"):
            for at, count in options.get(kind, []):
                if not self.base <= at <= at + 2 * count <= self.end:
                    raise ProjectError(f"the table at {at:04X} is outside the program")
                for word in range(at, at + 2 * count, 2):
                    self.words[word] = self.word(word)
                    if kind == "tables":
                        routines.append(self.word(word))
        ranges = [(at, at + 2) for at in self.words]
        swept = sweep_detailed(data, routines, cpu="z80", base=self.base, data_ranges=ranges,
                               zero_run_is_data=False)
        self.code = {record.address: record for record in swept.records}
        self.owner = {at: record.address for record in swept.records
                      for at in range(record.address, record.address + record.length)}
        self.labels: dict[int, str] = {}
        calls = set(routines) | {r.target for r in swept.records if r.flow == "call"}
        for at in calls | {r.target for r in swept.records if r.target is not None}:
            self.label(at, "sub" if at in calls else "loc")
        for target in self.words.values():
            self.label(target, "dat")
        for at in [*self.fixed, *(at for at, _ in options.get("tables", [])),
                   *(at for at, _ in options.get("pointers", []))]:
            self.label(at, "dat")
        for record in swept.records:
            for value in self.references(record):
                self.label(value, "dat")

    def word(self, at: int) -> int:
        return int.from_bytes(self.data[at - self.base:at - self.base + 2], "little")

    def inside(self, at: int) -> bool:
        return self.base <= at < self.end

    def label(self, at: int, kind: str) -> None:
        if self.inside(at) and self.owner.get(at, at) == at:
            self.labels.setdefault(at, f"{kind}_{at:04X}")

    def place(self, at: int) -> str:
        """The address as a label, or one plus an offset inside an instruction."""
        if at in self.labels:
            return self.labels[at]
        start = self.owner[at]
        self.labels.setdefault(start, f"loc_{start:04X}")
        return f"{self.labels[start]}+{at - start}"

    def references(self, record) -> list[int]:
        """The addresses in the program that an instruction names, jumps apart."""
        if record.target is not None or record.address in self.numbers or record.length < 3:
            return []
        found = [int(m.group(1), 16) for m in WORD.finditer(record.operands)]
        value = self.word(record.address + record.length - 2)
        return [value] if value in found and self.inside(value) else []

    def instruction(self, record) -> str:
        operands = WORD.sub(lambda m: _hex(int(m.group(1), 16),
                                           4 if int(m.group(1), 16) > 0xFF else 2),
                            record.operands)
        named = [record.target] if record.target is not None else self.references(record)
        if named and self.inside(named[0]) and record.mnemonic != "rst":
            operands = WORD.sub(lambda m: self.place(named[0]) if int(m.group(1), 16) == named[0]
                                else _hex(int(m.group(1), 16)), record.operands)
        return f"{record.mnemonic:<8}{operands}".rstrip()

    def lines(self) -> list[str]:
        for record in self.code.values():           # names every place before the first line
            self.instruction(record)
        out, at, fill = [], self.base, 0
        while at < self.end:
            if at in self.fixed:
                out += ["", f"; {self.fixed[at]}", f"\t\tds\t{_hex(at, 4)}-$,{_hex(fill)}"]
                fill = 0
            if at in self.labels:
                if self.labels[at].startswith("sub_"):
                    out.append("")
                out.append(f"{self.labels[at]}:")
            record = self.code.get(at)
            if record is None and at not in self.words and at + self.run(at) in self.fixed \
                    and self.run(at) >= RUN:
                fill = self.data[at - self.base]        # written by the ds of what is fixed
                at += self.run(at)
            elif record is not None:
                text = self.instruction(record)
                if not self.exact(record):
                    text = f"db\t{','.join(map(_hex, record.raw_bytes))}\t; {text}"
                out.append(f"\t\t{text}")
                at += record.length
            elif at in self.words:
                value = self.words[at]
                out.append(f"\t\tdw\t{self.place(value) if self.inside(value) else _hex(value, 4)}")
                at += 2
            else:
                at = self.bytes_line(at, out)
        return out

    @staticmethod
    def exact(record) -> bool:
        """Whether the assembler gives the instruction back as it is encoded."""
        try:
            return assemble(f"\t{record.mnemonic} {record.operands}\n", origin=record.address,
                            cpu="z80", preprocess=False).image == bytes(record.raw_bytes)
        except AssemblerError:
            return False

    def stops(self, at: int) -> bool:
        return at >= self.end or at in self.fixed or at in self.labels or at in self.code or at in self.words

    def run(self, at: int) -> int:
        """How many equal bytes start at an address, before anything else does."""
        end = at + 1
        while not self.stops(end) and self.data[end - self.base] == self.data[at - self.base]:
            end += 1
        return end - at

    def bytes_line(self, at: int, out: list[str]) -> int:
        size = self.run(at)
        if size >= RUN:
            out.append(f"\t\tds\t{size},{_hex(self.data[at - self.base])}")
            return at + size
        end = at + 1
        while end < at + 16 and not self.stops(end) and self.run(end) < RUN:
            end += 1
        out.append("\t\tdb\t" + ",".join(map(_hex, self.data[at - self.base:end - self.base])))
        return end


def z80_source(data: bytes, options: dict) -> str:
    program = _Program(data, options)
    return "\n".join([f"; Z80 program, loaded at {_hex(program.base, 4)}.",
                      f"\t\torg\t{_hex(program.base, 4)}", *program.lines()]) + "\n"


def z80_bytes(text: str, options: dict, folder: str | None = None) -> bytes:
    try:
        return bytes(assemble(text, cpu="z80", origin=options.get("base", 0),
                              base_dir=folder).image)
    except AssemblerError as exc:
        raise ProjectError(str(exc)) from exc
