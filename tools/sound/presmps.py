"""Songs and sound effects of Sega's pre-SMPS type 1 Z80 driver, as MML and back.

A bank is the block of data the driver sees at Z80 address `base`: tables of
little-endian pointers to song or effect headers, the headers and the tracks.
`decompile_bank` writes one text per piece of music - variants that share data
go together - and `compile_bank` builds the bank again with every pointer worked
out, so a track can grow or shrink. Unedited texts give the same bytes.

A header is the number of tracks and nine bytes a track: flags (bit 7 playing,
5 slides, 3 raw frequencies), channel, tick multiplier, address, transpose,
envelope, instrument and volume. In a track $80-$DF is a note ($80 a rest) with an
optional duration after it, $01-$7F a duration alone (the same note again) and
$E0-$FF a command. The notation is described in this package's README.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from tools.common import ToolError

NAMES = ("c", "c+", "d", "d+", "e", "f", "f+", "g", "g+", "a", "a+", "b")
CHANNELS = {0: "FM1", 1: "FM2", 2: "FM3", 4: "FM4", 5: "FM5", 6: "FM6", 10: "FM3M"}
IDS = {name: number for number, name in CHANNELS.items()}
TRACK = 9
LOOP, GOTO, CALL, RETURN, END = 0xF7, 0xF6, 0xF8, 0xF9, 0xF2
# parameter bytes of each command, as the driver skips them
SIZES = {**{code: 1 for code in range(0xE0, 0x100)}, 0xE5: 0, 0xE7: 3, 0xE8: 4, 0xF1: 0,
         END: 0, 0xF5: 2, GOTO: 2, LOOP: 4, CALL: 2, RETURN: 0, 0xFE: 4}
WORDS = {0xE5: "pause", 0xE7: "drumvol", 0xE8: "melody", 0xE9: "lfo", 0xEA: "fms", 0xEB: "ams",
         0xF1: "drums", END: "end", 0xF3: "noise", 0xF4: "envelope", GOTO: "goto", CALL: "call",
         RETURN: "return", 0xFC: "slide", 0xFD: "raw", 0xFE: "fm3", 0xFF: "pan"}
CODES = {word: code for code, word in WORDS.items()}
SHORT = {0xEF: "@", 0xF0: "v", 0xFA: "t"}
SIGNED = {0xE6: "v", 0xFB: "k"}
STEM = {"songs": ("#song", "Track"), "effects": ("#effect", "Effect")}
LINE = 92


class PreSmpsError(ToolError):
    """A bank the driver could not read, or a text that does not compile."""


@dataclass(frozen=True)
class State:
    """What a track has set that changes how its bytes read."""

    slide: bool = False
    raw: bool = False
    drums: bool = False


@dataclass
class Bank:
    base: int
    headers: dict = field(default_factory=dict)      # offset -> [ids]
    tokens: dict = field(default_factory=dict)       # offset -> (size, State)
    owners: dict = field(default_factory=dict)       # offset -> header offsets that reach it
    labels: dict = field(default_factory=dict)       # offset -> name
    runs: list = field(default_factory=list)         # (group, start, end)


def _word(data, at):
    return data[at] | data[at + 1] << 8


def _pointer(data, at, base):
    target = _word(data, at) - base
    if not 0 <= target < len(data):
        raise PreSmpsError(f"the pointer at ${at:04X} (${target + base:04X}) leaves the bank")
    return target


def _size(data, at, state):
    """Bytes of the note, duration or command at `at`."""
    if at >= len(data):
        raise PreSmpsError("a track runs past the bank")
    value = data[at]
    if value >= 0xE0:
        size = 1 + SIZES[value]
    elif state.raw:
        size = 4 if state.slide else 2 + _duration(data, at + 2)
    elif value < 0x80:
        size = 1
    elif state.slide and not state.drums:
        size = 4
    else:
        size = 1 + _duration(data, at + 1)
    if at + size > len(data):
        raise PreSmpsError("a track runs past the bank")
    return size


def _duration(data, at):
    return int(at < len(data) and data[at] < 0x80)


def _walk(bank, data, header, start, state):
    todo, seen = [(start, state)], set()
    while todo:
        at, state = todo.pop()
        while (at, state) not in seen:
            seen.add((at, state))
            size = _size(data, at, state)
            if bank.tokens.setdefault(at, (size, state))[0] != size:
                break       # a loop back with slides on reads the same bytes another way:
                            # the first reading is the one written
            bank.owners.setdefault(at, set()).add(header)
            value, first = data[at], data[at + 1] if at + 1 < len(data) else 0
            if value == 0xFC:
                state = State(first == 1, state.raw, state.drums)
            elif value == 0xFD:
                state = State(state.slide, first == 1, state.drums)
            elif value in (0xE8, 0xF1) and (state.drums or value == 0xF1):
                state = State(state.slide, state.raw, value == 0xF1)
            elif value in (LOOP, GOTO, CALL):
                todo.append((_pointer(data, at + (3 if value == LOOP else 1), bank.base), state))
            if value in (GOTO, END, RETURN):
                break
            at += size


def read_bank(data: bytes, kind: str, *, base: int, tables: list, fixed: bool = False) -> Bank:
    """Every header and track of the bank, read as the driver reads them."""
    if kind not in STEM:
        raise PreSmpsError(f"unknown kind of bank {kind!r}")
    bank = Bank(base)
    for table, count, first in tables:
        for index in range(count):
            header = _pointer(data, table + 2 * index, base)
            bank.headers.setdefault(header, []).append(first + index)
    for header in bank.headers:
        size = 1 + TRACK * data[header]
        if not data[header] or header + size > len(data):
            raise PreSmpsError(f"there is no header at ${header:04X}")
        bank.tokens[header] = (size, None)
        bank.owners[header] = {header}
        for index, at in enumerate(range(header + 1, header + size, TRACK)):
            flags, channel = data[at], data[at + 1]
            drums = kind == "songs" and index == 2 and channel == 2
            _walk(bank, data, header, _pointer(data, at + 3, base),
                  State(bool(flags & 0x20), bool(flags & 8), drums))
    _read_gaps(bank, data)
    _find_runs(bank)
    _name(bank, data, kind)
    return bank


def _read_gaps(bank, data):
    """Bytes between the tracks that nothing plays: read as a track when they are one."""
    position = min(bank.tokens)
    for at in [*sorted(bank.tokens), None]:
        if at is None:
            break
        if at < position:
            raise PreSmpsError(f"${at:04X} starts inside the bytes before it")
        while position < at:
            size = _size(data, position, State())
            target = {LOOP: 3, GOTO: 1, CALL: 1}.get(data[position])
            fits = position + size <= at
            if fits and target is not None:
                fits = 0 <= _word(data, position + target) - bank.base < len(data)
            bank.tokens[position] = (size, State()) if fits else (1, None)
            position += size if fits else 1
        position = at + bank.tokens[at][0]


def _find_runs(bank):
    """Group the headers that share data, and cut the bank where the group changes."""
    parent = {header: header for header in bank.headers}

    def root(header):
        while parent[header] != header:
            header = parent[header]
        return header

    for owners in bank.owners.values():
        first, *rest = sorted(root(h) for h in owners)
        for other in rest:
            parent[root(other)] = root(first)
    names = {}
    for header, ids in bank.headers.items():
        names[root(header)] = min(min(ids), names.get(root(header), 0x100))
    group = None
    for at, (size, _) in sorted(bank.tokens.items()):
        if at in bank.owners:
            group = f"{names[root(next(iter(bank.owners[at])))]:02X}"
        if bank.runs and bank.runs[-1][0] == group:
            bank.runs[-1][2] = at + size
        else:
            bank.runs.append([group, at, at + size])


def _targets(data, bank):
    for at, (_, state) in sorted(bank.tokens.items()):
        if state is not None and data[at] in (LOOP, GOTO, CALL):
            yield data[at], _pointer(data, at + (3 if data[at] == LOOP else 1), bank.base)


def _name(bank, data, kind):
    stem = STEM[kind][1]
    for header, ids in sorted(bank.headers.items()):
        for at in range(header + 1, header + bank.tokens[header][0], TRACK):
            target = _pointer(data, at + 3, bank.base)
            channel = CHANNELS.get(data[at + 1], f"{data[at + 1]:02X}").rstrip("M")
            bank.labels.setdefault(target, f"{stem}_{ids[0]:02X}_{channel}")
    group_of = lambda at: next(g for g, start, end in bank.runs if start <= at < end)
    counts = {}
    for value, target in _targets(data, bank):
        if target not in bank.tokens:
            raise PreSmpsError(f"${target:04X} is inside a note or a command")
        if target not in bank.labels and value != LOOP:
            word = "Sub" if value == CALL else "Part"
            key = (word, group_of(target))
            counts[key] = counts.get(key, 0) + 1
            bank.labels[target] = f"{word}_{key[1]}_{counts[key]}"


# text -----------------------------------------------------------------------

def _signed(value):
    return value - 0x100 if value & 0x80 else value


def _brackets(data, bank):
    """The loops that can be written as [ ]: {start: count}, {end token}."""
    loops = []
    for at, (size, state) in sorted(bank.tokens.items()):
        if state is not None and data[at] == LOOP:
            start = _pointer(data, at + 3, bank.base)
            run = next(r for r in bank.runs if r[1] <= at < r[2])
            if run[1] <= start <= at and not any(start <= h <= at for h in bank.headers):
                loops.append((start, at))
    kept = []
    for start, end in loops:
        if not any(a < start <= b < end or start < a <= end < b for a, b in kept):
            kept.append((start, end))
    opened = {}
    for start, _ in kept:
        opened[start] = opened.get(start, 0) + 1
    return opened, {end for _, end in kept}


def _header_lines(data, bank, header, kind):
    size = bank.tokens[header][0]
    ids = " ".join(f"${number:02X}" for number in bank.headers[header])
    lines = [f"{STEM[kind][0]} {ids}"]
    for at in range(header + 1, header + size, TRACK):
        flags, channel, ticks, _, _, transpose, envelope, voice, volume = data[at:at + TRACK]
        words = [CHANNELS.get(channel, f"${channel:02X}"),
                 bank.labels[_pointer(data, at + 3, bank.base)], f"t{ticks}",
                 f"k{_signed(transpose):+d}", f"v{volume}"]
        words += [f"flags ${flags:02X}"] if flags != 0x80 else []
        words += [f"envelope {envelope}"] if envelope else []
        words += [f"@{voice}"] if voice else []
        lines.append("#track " + " ".join(words))
    return lines


class _Writer:
    def __init__(self, data, bank):
        self.data, self.bank, self.octave = data, bank, None
        self.opened, self.closed = _brackets(data, bank)

    def note(self, value):
        octave, name = divmod(value - 0x81, 12)
        prefix = [] if octave + 1 == self.octave else [f"o{octave + 1}"]
        self.octave = octave + 1
        return prefix, NAMES[name]

    def command(self, at):
        value, params = self.data[at], self.data[at + 1:at + 1 + SIZES[self.data[at]]]
        if value in (GOTO, CALL):
            return f"{WORDS[value]} {self.bank.labels[_pointer(self.data, at + 1, self.bank.base)]}"
        if value == LOOP:
            index, count = params[:2]
            if at in self.closed:
                return f"]{count}" + (f",{index}" if index else "")
            target = _pointer(self.data, at + 3, self.bank.base)
            label = self.bank.labels.setdefault(target, f"Loop_{target:04X}")
            return f"loop {index},{count},{label}"
        if value == 0xEE and params[0] < 2:
            return "(" if params[0] else ")"
        if value in SHORT:
            return f"{SHORT[value]}{params[0]}"
        if value in SIGNED:
            return f"{SIGNED[value]}{_signed(params[0]):+d}"
        if value in WORDS:
            return " ".join([WORDS[value], ",".join(map(str, params))]).strip()
        return "{" + ",".join(f"${b:02X}" for b in self.data[at:at + 1 + len(params)]) + "}"

    def token(self, at, size, state):
        """The words of one note, duration or command."""
        data, value = self.data, self.data[at]
        if state is None:
            return ["{$%02X}" % value]
        if value >= 0xE0:
            return [self.command(at)]
        length = str(data[at + size - 1]) if size > 1 else ""
        if state.raw:
            length = f",{data[at + size - 1]}" if size > 2 else ""
            slide = f"~${data[at + 2]:02X}" if state.slide else ""
            return [f"f${value:02X}{data[at + 1]:02X}{slide}{length}"]
        if value < 0x80:
            return [f"*{value}"]
        slide = ""
        if state.slide and not state.drums:
            slide = f"~${data[at + 1]:02X},${data[at + 2]:02X},"
        if state.drums:
            return [f"x${value:02X}" + (f",{length}" if length else "")]
        if value == 0x80:
            return [f"r{slide}{length}"]
        prefix, name = self.note(value)
        return [*prefix, f"{name}{slide}{length}"]


def decompile_bank(data: bytes, kind: str, **options) -> dict[str, str]:
    """{first id in hex: text} of every piece of music, in the order of the ids."""
    bank = read_bank(data, kind, **options)
    writer = _Writer(data, bank)
    for at, (_, state) in sorted(bank.tokens.items()):        # names the loops left over
        if state is not None and data[at] == LOOP:
            writer.command(at)
    texts = {}
    for group, start, end in bank.runs:
        lines = texts.setdefault(group, [])
        lines += ["", "#block"] if lines else ["#block"]
        words = []

        def flush():
            if words:
                lines.append("  " + " ".join(words))
                words.clear()

        for at in [a for a in sorted(bank.tokens) if start <= a < end]:
            size, state = bank.tokens[at]
            if at in bank.headers:
                flush()
                lines += _header_lines(data, bank, at, kind)
                continue
            if at in bank.labels:
                flush()
                lines.append(f"{bank.labels[at]}:")
                writer.octave = None
            if at in writer.opened:
                flush()
                words += ["["] * writer.opened[at]
                writer.octave = None
            new = writer.token(at, size, state)
            if words and len("  " + " ".join([*words, *new])) > LINE:
                flush()
            words += new
            if state is not None and data[at] in (GOTO, END, RETURN, LOOP):
                flush()
                writer.octave = None
        flush()
    return {group: "\n".join(lines) + "\n" for group, lines in sorted(texts.items())}


# compiler -------------------------------------------------------------------

NUMBER = r"(?:\$[0-9A-Fa-f]+|\d+)"
NOTE = re.compile(rf"([a-gr])([+\-#]?)(?:~({NUMBER}),({NUMBER}),)?(\d*)")
RAW = re.compile(rf"f\$([0-9A-Fa-f]{{4}})(?:~({NUMBER}))?(?:,(\d+))?")
DRUM = re.compile(rf"x({NUMBER})(?:,(\d+))?")


def _number(text, low=0, high=0xFF):
    try:
        value = int(text[1:], 16) if text.startswith("$") else int(text)
    except ValueError:
        raise PreSmpsError(f"{text!r} is not a number") from None
    if not low <= value <= high:
        raise PreSmpsError(f"{text} is not between {low} and {high}")
    return value


class _Compiler:
    """One text: blocks of bytes with labels, headers and pointers to fill in."""

    def __init__(self, kind):
        self.kind = kind
        self.blocks = []            # (bytes, labels, pointers, headers)
        self.octave, self.loops, self.line = 4, [], 0

    def put(self, *values):
        self.blocks[-1][0].extend(values)

    def pointer(self, label):
        code, _, pointers, _ = self.blocks[-1]
        pointers.append((len(code), label, self.line))
        code.extend(b"\0\0")

    def compile(self, text):
        for self.line, line in enumerate(text.splitlines(), 1):
            line = line.split(";", 1)[0].rstrip()
            if line:
                self.read(line)
        self.close()
        return self.blocks

    def close(self):
        if self.loops:
            self.line = self.loops[-1][1]
            raise PreSmpsError("[ without its ]")

    def read(self, line):
        words = line.split()
        if words[0] == "#block":
            self.close()
            self.blocks.append((bytearray(), {}, [], {}))
        elif not self.blocks:
            raise PreSmpsError("a text starts with #block")
        elif words[0] == STEM[self.kind][0]:
            self.close()
            code, _, _, headers = self.blocks[-1]
            headers[len(code)] = [_number(word) for word in words[1:]]
            self.count = len(code)
            self.put(0)
        elif words[0] == "#track":
            self.track(words[1:])
        elif re.fullmatch(r"[A-Za-z]\w*:", line):
            code, labels, _, _ = self.blocks[-1]
            labels[line[:-1]] = len(code)
        else:
            while words:
                self.word(words.pop(0), words)

    def track(self, words):
        if len(words) < 2 or getattr(self, "count", None) is None:
            raise PreSmpsError("#track needs a channel and a label, after its header line")
        channel = IDS[words[0]] if words[0] in IDS else _number(words[0])
        fields = {"t": 1, "k": 0, "v": 0, "@": 0, "flags": 0x80, "envelope": 0}
        rest = words[2:]
        while rest:
            word = rest.pop(0)
            if word in ("flags", "envelope") and rest:
                fields[word] = _number(rest.pop(0))
            elif word[0] in "tv@":
                fields[word[0]] = _number(word[1:])
            elif word[0] == "k":
                fields["k"] = self.signed(word[1:])
            else:
                raise PreSmpsError(f"{word!r} is not a track setting")
        self.put(fields["flags"], channel, fields["t"])
        self.pointer(words[1])
        self.put(fields["k"], fields["envelope"], fields["@"], fields["v"])
        self.blocks[-1][0][self.count] += 1

    @staticmethod
    def signed(text):
        if not re.fullmatch(r"[+-]?\d+", text):
            raise PreSmpsError(f"{text!r} is not a number")
        value = int(text)
        if not -128 <= value <= 127:
            raise PreSmpsError(f"{text} is not between -128 and 127")
        return value & 0xFF

    def length(self, text):
        return [_number(text, 0, 0x7F)] if text else []

    def word(self, word, rest):
        if word in ("(", ")"):
            return self.put(0xEE, int(word == "("))
        if word == "[":
            return self.loops.append((self.label_here(), self.line))
        if word[0] == "]":
            if not self.loops:
                raise PreSmpsError("] without its [")
            count, _, index = word[1:].partition(",")
            self.put(LOOP, _number(index or "0"), _number(count))
            return self.pointer(self.loops.pop()[0])
        if word[0] == "{" and word[-1] == "}":
            return self.put(*(_number(value) for value in word[1:-1].split(",")))
        if word in ("<", ">"):
            self.octave += 1 if word == ">" else -1
            return None
        if re.fullmatch(r"o\d", word):
            self.octave = int(word[1:])
            return None
        if re.fullmatch(r"\*\d+", word):
            return self.put(_number(word[1:], 0, 0x7F))
        if word == "loop" and rest:
            index, count, label = (rest.pop(0).split(",") + ["", ""])[:3]
            self.put(LOOP, _number(index), _number(count))
            return self.pointer(label)
        if word in CODES:
            return self.command(CODES[word], rest)
        match = DRUM.fullmatch(word)
        if match:
            return self.put(_number(match[1], 0x7F, 0xDF), *self.length(match[2]))
        match = RAW.fullmatch(word)
        if match:
            slide = [_number(match[2])] if match[2] else []
            return self.put(int(match[1][:2], 16), int(match[1][2:], 16), *slide,
                            *self.length(match[3]))
        match = NOTE.fullmatch(word)
        if match:
            return self.note(match)
        for table, read in ((SIGNED, self.signed), (SHORT, _number)):
            for code, letter in table.items():
                relative = word[1:2] in ("+", "-")
                if word[0] == letter and len(word) > 1 and relative == (table is SIGNED):
                    return self.put(code, read(word[1:]))
        raise PreSmpsError(f"{word!r} is not a word of this notation")

    def label_here(self):
        code, labels, _, _ = self.blocks[-1]
        name = f"[{len(self.blocks)}.{len(code)}"
        labels[name] = len(code)
        return name

    def command(self, code, rest):
        self.put(code)
        if SIZES[code] == 0:
            return None
        if not rest:
            raise PreSmpsError(f"{WORDS[code]} needs a value")
        value = rest.pop(0)
        if code in (GOTO, CALL):
            return self.pointer(value)
        values = value.split(",")
        if len(values) != SIZES[code]:
            raise PreSmpsError(f"{WORDS[code]} takes {SIZES[code]} values, not {len(values)}")
        return self.put(*(_number(v) for v in values))

    def note(self, match):
        name, sign, first, second, length = match.groups()
        if name == "r":
            if sign:
                raise PreSmpsError(f"{match[0]!r} is not a rest")
            value = 0x80
        else:
            sign = {"+": 1, "#": 1, "-": -1, "": 0}[sign]
            value = 0x81 + 12 * (self.octave - 1) + NAMES.index(name) + sign
            if not 0x81 <= value <= 0xDF:
                raise PreSmpsError(f"{match[0]} in octave {self.octave} is out of range")
        slide = [_number(first), _number(second)] if first else []
        return self.put(value, *slide, *self.length(length))


def compile_bank(data: bytes, texts: dict[str, str], kind: str, *, base: int, tables: list,
                 fixed: bool = False) -> bytes:
    """`data` with its music replaced by `texts`, one for every group of
    `decompile_bank`. `fixed` keeps the bank's size: less music is padded."""
    bank = read_bank(data, kind, base=base, tables=tables)
    compiled = {}
    for group in {run[0] for run in bank.runs}:
        compiler = _Compiler(kind)
        try:
            compiled[group] = compiler.compile(texts[group])
        except PreSmpsError as exc:
            raise PreSmpsError(f"{group}, line {compiler.line}: {exc}") from exc
        expected = sum(run[0] == group for run in bank.runs)
        if len(compiled[group]) != expected:
            raise PreSmpsError(f"{group}, line 1: {len(compiled[group])} blocks, not {expected}")
    start, end = bank.runs[0][1], bank.runs[-1][2]
    out, labels, headers, pointers, used = bytearray(data[:start]), {}, {}, [], {}
    for group, _, _ in bank.runs:
        index = used[group] = used.get(group, -1) + 1
        code, names, places, starts = compiled[group][index]
        origin = len(out)
        for name, at in names.items():
            key = (group, name) if name[0] == "[" else name
            if key in labels:
                raise PreSmpsError(f"{group}, line 1: the label {name} is there twice")
            labels[key] = origin + at
        pointers += [(origin + at, name, group, line) for at, name, line in places]
        headers.update({number: origin + at for at, ids in starts.items() for number in ids})
        out += code
    tail = data[end:]
    grown = len(out) + len(tail) - len(data)
    if fixed and grown > 0:
        raise PreSmpsError(f"the music is {grown} byte{'s' * (grown != 1)} too long: "
                           f"the driver's memory has no room for it")
    out += tail + bytes(-grown if fixed else 0)
    if base + len(out) > 0x10000:
        raise PreSmpsError(f"the bank is {base + len(out) - 0x10000} bytes longer than the Z80 sees")
    for at, name, group, line in pointers:
        target = labels.get((group, name) if name[0] == "[" else name)
        if target is None:
            raise PreSmpsError(f"{group}, line {line}: there is no label {name}")
        out[at:at + 2] = (base + target).to_bytes(2, "little")
    for table, count, first in tables:
        for number in range(first, first + count):
            if number not in headers:
                raise PreSmpsError(f"no text holds number ${number:02X}")
            at = table + 2 * (number - first)
            out[at:at + 2] = (base + headers[number]).to_bytes(2, "little")
    return bytes(out)
