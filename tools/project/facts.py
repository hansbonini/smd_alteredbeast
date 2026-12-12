"""Declarative facts about a ROM, re-proved from its bytes on every run.

A fact is what a person learned by reading the code: "this LEA loads a
Kosinski stream", "this table holds 57 records of (VDP command, stream)",
"this JMP (A3) only ever reaches these four routines". The project records it
in project.yaml; the verifiers here check it against the dump and turn it into
map regions. Nothing is trusted: an instruction is decoded again, a table is
parsed again, a stream is decoded strictly and measured again.

Fact kinds (addresses are hex integers, ``0x008458`` in project.yaml; hex
strings such as ``"008458"`` are read too):

``pointers`` (in a ``table``)  names of record fields that hold ROM addresses:
    each value must lie in the image and is written as a label, or the nearest
    label plus an offset.

``operand``  ``{"at", "is", "operands"}``: the instruction at ``at`` (it must
    print as ``is``) is written with ``operands``, an operand text over labels
    (``#(DacBank>>16)&$FF,(a1)+``); it must assemble to the dump bytes with the
    project's names (tools.project.expressions).

``expr``  ``{"region", "fields": [{"at", "type", "expr"}]}``: fields of a
    region written as expressions over labels (``type`` ``b``, ``w``, ``l``,
    or ``wle`` for a little-endian word); each must equal the dump bytes.

``align``  ``{"region", "boundary", "fill"}``: ``align boundary,fill`` is
    written before the region, which must already sit on that boundary.
    ``"absorb"`` names the ``padding`` region just before it: the align writes
    those bytes, so what comes earlier can grow into them and the region stays.

``instruction``  ``{"at": "008458", "is": "LEA $00008672(PC),A1"}``: the
    instruction decoded at ``at`` must print exactly as ``is``. Used inside
    the other facts as their ``code`` list (the code that proves the use).

``stream``  a compressed stream at ``start``: decoded strictly with
    ``codec``, its length is the shortest prefix with the same output
    (tools.codecs ``return_consumed``). Optional ``decoded_size`` must match.
    Becomes one region of ``class`` named ``name``.

``table``  a pointer table at ``start``, parsed from a declared layout:

    ``"entries": "offsets"``  word offsets from the table start; the count is
        the first offset / 2 and the first target must follow the offsets.
    ``"entries": {"count": N, "record": ["cmd:l", "stream:l"]}``  N records
        of named fields (``:b``, ``:w``, ``:l``; ``:dma`` is the 3 words a
        program writes to VDP registers 21-23, ``$95xx $96xx $97xx``, read as
        the DMA source address they set).
    ``"target"`` (offsets only)  ``"stream"``: each offset points at a stream;
        ``{"count": "dbf.w", "record": [...]}``: each offset points at a list,
        a count word (entries - 1, negative = empty, as a DBF loop uses it)
        followed by records; ``{"record": [...]}`` (no count): each offset
        points at one record (only the declared fields are parsed; bytes
        between records stay raw inside the table). Lists and records are
        part of the table region; the generator labels them with ``"name"``
        (a template with ``{index}``, default ``<table>_{index:02X}``).
    ``"streams"`` (optional) says which record fields point at streams:
        ``{"codec", "class", "name"}`` for the fields named ``stream``, or a
        mapping ``{field: {"codec", "class", "name"}}`` when a record holds
        several kinds (field names may repeat). ``name`` is a template
        (``{addr}``). ``"skip": N`` when the routine handles N bytes at the
        pointer itself (a header it copies) and decodes from pointer + N.
    ``"code_fields"`` (records only) says which ``:w``/``:l`` fields hold the
    address of code, ``{field: {"high": {index: word}}}``: a routine that
    reads the table jumps to (high word << 16) + the field, the high word
    being that of the largest listed index at or below the entry's (0 when
    none, as for a word sign-extended into a register cleared first). Each
    target must start an instruction of the final code; the targets seed the
    sweep.
    ``"formats"`` (records only) says which fields point at structured data
    measured by a format parser (``tools.sound`` ``FORMATS``, e.g. songs):
    ``{field: {"format", "class", "name"}}``. Each target becomes a region
    of ``class`` named ``name`` (``{addr}``). A target owns the parts the
    parser finds from its start up to the next target or fact; parts outside
    that (a voice table two effects share) must lie inside another fact.
    ``"invalid": "stale"`` keeps a record whose stream fields do not all
    decode, or whose code field points outside the image, at an odd address
    or inside another fact, as a stale entry instead of failing (the fields
    that hold are still used). ``"index_base"`` numbers the entries.
    ``"ends_at_code"``: the table must end exactly where this routine starts
    (checked by recon after the sweep).

``block``  raw bytes of a known kind from ``start`` to ``end`` (e.g.
    uncompressed tiles a routine sends by DMA): ``class``, ``name``,
    ``evidence``, optional ``tier`` and ``code``. Nothing to decode; the
    region is typed by the evidence. ``pointers`` lists its absolute long
    pointers as ``[address, count]`` runs: each is written as a label.
    Class ``padding`` with ``fill`` is a run of that byte, written as `dcb.b`.

``tree``  a tree of offset tables ending in lists (sprite mappings and the
    like), walked from ``start`` by ``levels``; every node is read again and
    the region runs to the last byte any node reaches. Each level but the
    last is ``{"offsets": {...}}``: ``count`` is ``"first-offset"`` (the
    first word / 2), ``"min-offset"`` (words up to the smallest offset read,
    for tables not in order), ``"until-negative"`` (words up to a negative
    one, which ends the node) or ``"byte"`` (the node's first byte); ``header`` bytes
    come before the words (default 0); ``mask`` keeps the offset bits
    (default ``0xFFFF``); offsets count from the node start; ``direct_from``
    N makes the offsets from index N point one level further down (a table
    whose later entries skip a level, e.g. palettes kept as single lists
    after pairs). The last level
    is ``{"list": {...}}``: ``count`` ``"byte+1"`` (the first byte holds the
    records - 1, a negative byte is an empty list of that one byte; with
    ``count_at`` N it is byte N of the header),
    ``header`` bytes (including that count byte) and ``record`` bytes; or
    ``count`` ``"flag"``: records of ``record`` bytes up to and including the
    first whose big-endian value has a bit of ``flag`` set (a palette list
    whose last word has bit 0 set); or a fixed ``count`` (an integer) of
    ``record`` bytes after ``header``.
    A level may be ``{"pointers": {"count", "header"}}`` instead of offsets:
    absolute longs, each to a node of the next level. ``count`` is an integer,
    ``"byte"`` (the node's first byte) or ``"lowest-target"`` (longs up to the
    lowest address after the node that one of them holds); ``direct`` lists the
    entries that point one level further down; with ``"invalid": "end"`` the
    pointers end at the first value that is no address in the image (a count
    larger than the pointers the program has). Every pointer is written as a label.
    ``nodes`` lists ``[address, level]`` of nodes the code reaches without the
    tables above them; ``pointers`` lists ``[address, count]`` runs of longs
    outside any node that hold addresses, to be written as labels too.
    Shared nodes are read once. An optional ``end`` bounds the tree when it
    points at nodes kept elsewhere (a frame several trees share): the nodes
    from ``start`` to ``end`` must reach ``end`` exactly, and every node
    outside them must lie inside another fact.

``indirect``  an indirect jump (``JMP (An)``) resolved by hand: every load of
    the register, the saved copy, the ranges where nothing else may write it
    and the only entries into the routine body. Checked against the final
    instruction chain; the targets seed the sweep.

``entry``  routines no jump in the image shows: ``at`` lists their addresses,
    ``code`` the instructions that prove the use (required). They seed the
    sweep. For code the program copies to RAM and calls there, ``code`` holds
    the copy and a call. For an address kept in a variable, ``slot`` lists the
    variable's spellings: every instruction that writes it must be in
    ``code``, and what they write must be exactly the ``at`` addresses.
    ``jump`` names the indirect jump through it, which is then resolved.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from tools.codecs import decode as codec_decode
from tools.codecs import get as codec_get
from tools.codecs.common import CodecError
from tools.common import ToolError
from tools.disassembler.api import decode

from .errors import FactError

SIZES = {"b": 1, "w": 2, "l": 4, "dma": 6}
MAX_LIST_BYTES = 0x10000
DMA_PREFIXES = (0x95, 0x96, 0x97)


def address(text) -> int:
    return text if isinstance(text, int) else int(text, 16)


def instruction_text(data: bytes, at: int) -> str:
    record = decode(data[at:at + 10], address=at, count=1).records[0]
    return f"{record.mnemonic} {record.operands}".strip()


def check_instructions(data: bytes, code: list, what: str) -> None:
    """Every {"at", "is"} must decode to exactly that text."""
    for item in code:
        at = address(item["at"])
        found = instruction_text(data, at)
        if found != item["is"]:
            raise FactError(f"{what}: {at:06X} is {found}, expected {item['is']}")


def measure_stream(data: bytes, start: int, codec: str) -> tuple[int, int]:
    """(end, decoded size) of the strict stream at start."""
    if not 0 <= start < len(data):
        raise FactError(f"stream {start:06X} is outside the image")
    if not codec_get(codec).bounded:
        raise FactError(f"{codec} has no end marker or size: a stream length cannot be proved")
    try:
        output, used = codec_decode(codec, data[start:], return_consumed=True)
    except CodecError as exc:
        raise FactError(f"{start:06X} is not a {codec} stream: {exc}") from exc
    return start + used, len(output)


def decodes(data: bytes, start: int, codec: str) -> bool:
    if not 0 <= start < len(data):
        return False
    try:
        codec_decode(codec, data[start:])
    except CodecError:
        return False
    return True


@dataclass
class Stream:
    start: int
    end: int
    decoded_size: int
    codec: str
    cls: str
    name: str
    refs: list = field(default_factory=list)
    evidence: str = ""
    tier: str | None = None


@dataclass
class Table:
    start: int
    end: int
    fact: dict
    stale: list = field(default_factory=list)
    code: list = field(default_factory=list)         # (target, label, index, field address)
    formatted: list = field(default_factory=list)    # (target, label, format spec)


@dataclass
class Block:
    start: int
    end: int
    fact: dict
    links: list = field(default_factory=list)        # its pointers, see Link


@dataclass(frozen=True)
class Link:
    """A relative offset inside a region: the field at `at` holds target - base,
    plus `flags` in the bits that are not part of the offset. A long (``l``) is
    the address of the target itself (base 0)."""

    at: int
    type: str           # w, wle for a little-endian word, or l for a pointer
    base: int
    target: int
    flags: int = 0


def crossing(links, start: int, end: int) -> list[Link]:
    """The links of start..end that lead to another region, and every pointer,
    in address order."""
    return sorted((link for link in set(links) if start <= link.at < end
                   and (link.type == "l" or not start <= link.target < end)),
                  key=lambda link: link.at)


@dataclass
class Formatted:
    """A region measured by a format parser."""

    start: int
    end: int
    fact: dict
    outside: list = field(default_factory=list)      # parts owned by other facts
    links: list = field(default_factory=list)        # offsets to other regions, see Link


@dataclass
class Tree:
    start: int
    end: int
    fact: dict
    nodes: list = field(default_factory=list)        # node count per level
    outside: list = field(default_factory=list)      # (start, end) of nodes past `end`
    links: list = field(default_factory=list)        # offsets to other regions, see Link
    spans: list = field(default_factory=list)        # (start, end, level) of every node
    offsets: list = field(default_factory=list)      # every offset word, as Links


def block_pointers(data: bytes, fact: dict, start: int, end: int) -> list[Link]:
    """The pointers a block declares, each checked to be an address of the image."""
    links = []
    for first, count in fact.get("pointers", []):
        for at in range(address(first), address(first) + 4 * count, 4):
            if not start <= at <= end - 4:
                raise FactError(f"{fact['name']}: the pointer at {at:06X} is outside the block")
            target = _value(data, at, 4)
            if not 0x200 <= target < len(data):
                raise FactError(f"{fact['name']}: {at:06X} holds {target:08X}, not an address")
            links.append(Link(at, "l", 0, target))
    return sorted(set(links), key=lambda link: link.at)


def read_tree(data: bytes, fact: dict) -> Tree:
    """Walk a tree fact: its extent and the number of nodes per level."""
    name, base = fact["name"], address(fact["start"])
    levels = fact["levels"]
    if not levels or "list" not in levels[-1] or any(
            "offsets" not in lv and "pointers" not in lv for lv in levels[:-1]):
        raise FactError(f"{name}: levels must be offsets or pointers levels ending in one "
                        f"list level")
    seen = [set() for _ in levels]
    spans, placed, links = [], [], []
    todo = [(base, 0)]
    for at, depth in fact.get("nodes", []):
        if not 0 <= depth < len(levels):
            raise FactError(f"{name}: there is no level {depth} for the node at {address(at):06X}")
        todo.append((address(at), depth))
    loose = block_pointers(data, {"name": name, "pointers": fact.get("pointers", [])}, base,
                           address(fact["end"]) if "end" in fact else len(data))
    while todo:
        at, depth = todo.pop()
        if at in seen[depth]:
            continue
        if not 0 <= at < len(data):
            raise FactError(f"{name}: a level {depth} node at {at:06X} is outside the image")
        seen[depth].add(at)
        if depth == len(levels) - 1:
            spec = levels[depth]["list"]
            if spec.get("count") == "byte+1":
                count_at = spec.get("count_at", 0)
                first = _value(data, at + count_at, 1)
                size = count_at + 1 if first & 0x80 else spec["header"] + spec["record"] * (first + 1)
            elif isinstance(spec.get("count"), int) and spec["count"] > 0:
                size = spec.get("header", 0) + spec["record"] * spec["count"]
            elif spec.get("count") == "flag":
                record, flag = spec["record"], spec["flag"]
                size = spec.get("header", 0)
                while True:
                    if size > MAX_LIST_BYTES:
                        raise FactError(f"{name}: the list at {at:06X} has no record with "
                                        f"flag {flag:#x}")
                    size += record
                    if _value(data, at + size - record, record) & flag:
                        break
            else:
                raise FactError(f"{name}: list count {spec.get('count')!r} is not supported")
            spans.append((at, at + size))
            placed.append((at, at + size, depth))
            continue
        if "pointers" in levels[depth]:
            spec = levels[depth]["pointers"]
            first, count = at + spec.get("header", 0), spec.get("count")
            if count == "byte":
                count = _value(data, at, 1)
            elif count == "lowest-target":
                count, lowest = 0, len(data)
                while first + 4 * count < lowest:
                    target = _value(data, first + 4 * count, 4)
                    if target > at:
                        lowest = min(lowest, target)
                    count += 1
            elif not isinstance(count, int) or count < 1:
                raise FactError(f"{name}: pointers count {count!r} is not supported")
            if spec.get("invalid") == "end":
                count = next((i for i in range(count)
                              if not 0x200 <= _value(data, first + 4 * i, 4) < len(data)), count)
            spans.append((at, first + 4 * count))
            placed.append((*spans[-1], depth))
            direct = set(spec.get("direct", []))
            if direct and (depth + 2 >= len(levels) or not direct <= set(range(count))):
                raise FactError(f"{name}: direct at level {depth} names entries of the node and "
                                f"needs two levels below it")
            for index, field_at in enumerate(range(first, first + 4 * count, 4)):
                target = _value(data, field_at, 4)
                todo.append((target, depth + 2 if index in direct else depth + 1))
                links.append(Link(field_at, "l", 0, target))
            continue
        spec = levels[depth]["offsets"]
        header, mask = spec.get("header", 0), spec.get("mask", 0xFFFF)
        if spec.get("count") == "first-offset":
            count = _value(data, at + header, 2) // 2
        elif spec.get("count") == "min-offset":
            count, lowest = 0, None
            while lowest is None or 2 * count < lowest:
                word = _value(data, at + header + 2 * count, 2) & mask
                lowest = word if lowest is None else min(lowest, word)
                count += 1
                if lowest == 0:
                    raise FactError(f"{name}: a level {depth} offset at {at:06X} is 0")
        elif spec.get("count") == "byte":
            count = _value(data, at, 1)
        elif spec.get("count") == "until-negative":
            count = 0
            while not _value(data, at + header + 2 * count, 2) & 0x8000:
                count += 1
                if 2 * count > MAX_LIST_BYTES:
                    raise FactError(f"{name}: the offsets at {at:06X} have no negative end")
        else:
            raise FactError(f"{name}: offsets count {spec.get('count')!r} is not supported")
        words = at + header
        spans.append((at, words + 2 * count + (2 if spec.get("count") == "until-negative" else 0)))
        placed.append((*spans[-1], depth))
        direct = spec.get("direct_from")
        if direct is not None and depth + 2 >= len(levels):
            raise FactError(f"{name}: direct_from at level {depth} needs two levels below it")
        for index in range(count):
            below = depth + 2 if direct is not None and index >= direct else depth + 1
            word = _value(data, words + 2 * index, 2)
            todo.append((at + (word & mask), below))
            links.append(Link(words + 2 * index, "w", at, at + (word & mask),
                              word & ~mask & 0xFFFF))
    links += loose
    outside = []
    if "end" in fact:
        bound = address(fact["end"])
        inside = [(a, b) for a, b in spans if base <= a < bound]
        outside = sorted({(a, b) for a, b in spans if not base <= a < bound})
        straddle = [a for a, b in inside if b > bound]
        if straddle:
            raise FactError(f"{name}: the node at {straddle[0]:06X} runs past end {bound:06X}")
        end = max([b for _, b in inside] + [link.at + 4 for link in loose])
        if end != bound:
            raise FactError(f"{name}: the nodes from {base:06X} reach {end:06X}, not end {bound:06X}")
    else:
        end = max(b for _, b in spans)
    if end > len(data) or any(b > len(data) for _, b in outside):
        raise FactError(f"{name}: the tree runs past the image")
    placed = sorted(placed, key=lambda node: (node[0], node[2]))
    return Tree(base, end, fact, [len(s) for s in seen], outside, crossing(links, base, end),
                placed, sorted(set(links), key=lambda link: link.at))


@dataclass
class Proven:
    """Everything the facts of a project prove about one image."""

    streams: dict = field(default_factory=dict)      # start -> Stream
    tables: list = field(default_factory=list)       # Table
    indirect: list = field(default_factory=list)     # the indirect facts
    entries: list = field(default_factory=list)      # the entry facts
    blocks: list = field(default_factory=list)       # Block and Tree
    code: list = field(default_factory=list)         # (target, label) from table code fields
    operands: dict = field(default_factory=dict)     # at -> operand fact
    exprs: list = field(default_factory=list)        # expr facts
    aligns: list = field(default_factory=list)       # align facts

    def ranges(self) -> list[tuple[int, int]]:
        return sorted([(t.start, t.end) for t in self.tables]
                      + [(s.start, s.end) for s in self.streams.values()]
                      + [(b.start, b.end) for b in self.blocks])


def _value(data: bytes, at: int, size: int) -> int:
    if at + size > len(data):
        raise FactError(f"table field at {at:06X} runs past the image")
    return int.from_bytes(data[at:at + size], "big")


def _record_layout(spec: list) -> tuple[list[tuple[str, int, int]], int]:
    fields, offset = [], 0
    for item in spec:
        name, _, size = item.partition(":")
        if size not in SIZES:
            raise FactError(f"record field {item!r}: size must be b, w, l or dma")
        fields.append((name, offset, SIZES[size]))
        offset += SIZES[size]
    return fields, offset


def dma_source(data: bytes, at: int) -> int:
    """The DMA source address set by the words $95xx $96xx $97xx at `at`."""
    words = [_value(data, at + 2 * i, 2) for i in range(3)]
    if [w >> 8 for w in words] != list(DMA_PREFIXES):
        raise FactError(f"{at:06X}: {' '.join(f'{w:04X}' for w in words)} are not the VDP "
                        f"DMA source registers 21-23 ($95xx $96xx $97xx)")
    low, middle, high = (w & 0xFF for w in words)
    return (((high & 0x7F) << 16) | (middle << 8) | low) << 1


def field_value(data: bytes, at: int, size: int) -> int:
    return dma_source(data, at) if size == SIZES["dma"] else _value(data, at, size)


def _records(data, at, count, spec):
    """Each record as a list of (field name, value): names may repeat."""
    fields, width = _record_layout(spec)
    for index in range(count):
        base = at + index * width
        yield [(name, field_value(data, base + offset, size)) for name, offset, size in fields]
    return


def stream_specs(fact: dict) -> dict[str, dict]:
    """{field name: {codec, class, name}} for the stream fields of a table fact."""
    streams = fact.get("streams", {})
    specs = {"stream": streams} if "codec" in streams else dict(streams)
    for field_name, spec in specs.items():
        missing = {"codec", "class", "name"} - set(spec) if isinstance(spec, dict) else {"all"}
        if missing:
            raise FactError(f"{fact['name']}: streams.{field_name} needs codec, class and name")
        if not isinstance(spec.get("skip", 0), int) or spec.get("skip", 0) < 0:
            raise FactError(f"{fact['name']}: streams.{field_name}.skip must be a byte count")
    return specs


def format_specs(fact: dict) -> dict[str, dict]:
    """{field name: {format, class, name}} for the format fields of a table fact."""
    specs = dict(fact.get("formats", {}))
    for field_name, spec in specs.items():
        missing = {"format", "class", "name"} - set(spec) if isinstance(spec, dict) else {"all"}
        if missing:
            raise FactError(f"{fact['name']}: formats.{field_name} needs format, class and name")
    return specs


def code_specs(fact: dict) -> dict[str, dict[int, int]]:
    """{field name: {first index: high word}} for the code fields of a table fact."""
    specs = {}
    for field_name, spec in fact.get("code_fields", {}).items():
        if not isinstance(spec, dict) or set(spec) - {"high"}:
            raise FactError(f"{fact['name']}: code_fields.{field_name} takes only high")
        specs[field_name] = {address(k) if isinstance(k, str) and k.lower().startswith("0x")
                             else int(k): int(v) for k, v in spec.get("high", {}).items()}
    return specs


def _code_targets(data, fact, at, index, label):
    """(target, label, index, field address) for the code fields of the record at `at`."""
    specs = code_specs(fact)
    found = []
    for name, offset, size in _record_layout(fact["entries"]["record"])[0]:
        if name not in specs:
            continue
        if size not in (2, 4):
            raise FactError(f"{fact['name']}: code field {name} must be :w or :l")
        high = [word for first, word in sorted(specs[name].items()) if first <= index]
        value = _value(data, at + offset, size)
        found.append((((high[-1] if high else 0) << 16) + value, label, index, at + offset))
    return found


def read_table(data: bytes, fact: dict) -> tuple[Table, list[tuple[int, str, dict]]]:
    """Parse a table fact: its extent and the (stream, reference, spec) triples."""
    base, name = address(fact["start"]), fact["name"]
    entries = fact["entries"]
    first = fact.get("index_base", 0)
    specs = stream_specs(fact)
    refs, stale, code = [], [], []
    if (fact.get("code_fields") or fact.get("formats")) and not isinstance(entries, dict):
        raise FactError(f"{name}: code and format fields need a record layout")
    pointers = fact.get("pointers", [])
    if pointers:
        layout = entries if isinstance(entries, dict) else fact.get("target")
        if not isinstance(layout, dict):
            raise FactError(f"{name}: pointer fields need a record layout")
        fields = {field for field, _, _ in _record_layout(layout["record"])[0]}
        unknown = [field for field in pointers if field not in fields]
        if unknown:
            raise FactError(f"{name}: pointers names no field {', '.join(unknown)}")
    formats = format_specs(fact)
    formatted = []

    def streams_of(record, label):
        for field, value in record:
            if field in pointers and not 0 <= value < len(data):
                raise FactError(f"{label}.{field} = {value:#x} is not an address in the image")
        return [(value + specs[field].get("skip", 0), label, specs[field])
                for field, value in record if field in specs]
    if entries == "offsets":
        head = _value(data, base, 2)
        count = head // 2
        if count == 0 or head % 2:
            raise FactError(f"{name}: first offset {head:#x} is not a table size")
        offsets = [_value(data, base + 2 * i, 2) for i in range(count)]
        if min(offsets) != 2 * count:
            raise FactError(f"{name}: the first target is not right after {count} offsets")
        end = base + 2 * count
        target = fact.get("target", "stream")
        for index, offset in enumerate(offsets):
            label = f"{name}[{index + first}]"
            at = base + offset
            if target == "stream":
                if set(specs) != {"stream"}:
                    raise FactError(f"{name}: offsets to streams take one streams spec")
                refs.append((at, label, specs["stream"]))
                continue
            _, width = _record_layout(target["record"])
            if "count" not in target:
                for record in _records(data, at, 1, target["record"]):
                    refs += streams_of(record, label)
                end = max(end, at + width)
                continue
            if target["count"] != "dbf.w":
                raise FactError(f"{name}: list count {target['count']!r} is not supported")
            items = _value(data, at, 2)
            items = 0 if items & 0x8000 else items + 1
            for record in _records(data, at + 2, items, target["record"]):
                refs += streams_of(record, label)
            end = max(end, at + 2 + width * items)
    elif isinstance(entries, dict):
        count = entries["count"]
        _, width = _record_layout(entries["record"])
        end = base + width * count
        for index, record in enumerate(_records(data, base, count, entries["record"])):
            code += _code_targets(data, fact, base + width * index, index + first,
                                  f"{name}[{index + first}]")
            formatted += [(value, f"{name}[{index + first}]", formats[field_name])
                          for field_name, value in record if field_name in formats]
            found = streams_of(record, f"{name}[{index + first}]")
            if fact.get("invalid") == "stale":
                good = [ref for ref in found if decodes(data, ref[0], ref[2]["codec"])]
                if len(good) < len(found):
                    stale.append(index + first)
                found = good
            refs += found
    else:
        raise FactError(f"{name}: entries {entries!r} is not a known layout")
    return Table(base, end, fact, stale, code, formatted), refs


def _measure_formats(data: bytes, proven: Proven) -> None:
    """Regions for the format fields of the tables (see ``formats``)."""
    targets: dict[int, tuple[dict, list[str]]] = {}
    for table in proven.tables:
        for start, label, spec in table.formatted:
            known = targets.setdefault(start, (spec, []))
            if (known[0]["format"], known[0]["class"]) != (spec["format"], spec["class"]):
                raise FactError(f"{start:06X} is claimed as {known[0]['format']} and "
                                f"{spec['format']}")
            known[1].append(label)
    if not targets:
        return
    from tools.sound.mucom68k import FORMATS
    bounds = sorted(set(targets) | {s for s, _ in proven.ranges()})
    for start, (spec, refs) in sorted(targets.items()):
        parser = FORMATS.get(spec["format"])
        if parser is None:
            raise FactError(f"unknown format {spec['format']!r}")
        try:
            layout = parser(data, start)
        except ToolError as exc:
            raise FactError(f"{refs[0]} at {start:06X} is not {spec['format']}: {exc}") from exc
        bound = next((b for b in bounds if b > start), len(data))
        owned = [(a, b) for a, b in layout.spans if start <= a < bound]
        end = max(b for _, b in owned)
        if end > bound:
            raise FactError(f"{refs[0]} at {start:06X} runs to {end:06X}, past {bound:06X}")
        outside = [(a, b) for a, b in layout.spans if not start <= a < bound]
        name = spec["name"].format(addr=f"{start:06X}")
        evidence = (f"{spec['format']}, {layout.tracks} tracks, {layout.voices} voices "
                    f"({end - start} bytes); pointed to by {', '.join(refs)}")
        if outside:
            evidence += "; also uses " + ", ".join(f"{a:06X}-{b:06X}" for a, b in outside)
        fact = {"name": name, "class": spec["class"], "evidence": evidence, "tier": "confirmed"}
        links = [Link(*link) for link in layout.links]
        proven.blocks.append(Formatted(start, end, fact, outside, crossing(links, start, end)))


def prove(data: bytes, facts: list[dict]) -> Proven:
    """Check every stream and table fact against the bytes."""
    proven = Proven()

    def add_stream(start, codec, cls, name, ref, item=None):
        if start in proven.streams:
            known = proven.streams[start]
            if (known.codec, known.cls) != (codec, cls):
                raise FactError(f"{start:06X} is claimed as {known.codec} and {codec}")
            if ref:
                known.refs.append(ref)
            return known
        end, size = measure_stream(data, start, codec)
        stream = Stream(start, end, size, codec, cls, name, [ref] if ref else [])
        if item is not None:
            stream.evidence = item.get("evidence", "")
            stream.tier = item.get("tier")
            if "decoded_size" in item and address(item["decoded_size"]) != size:
                raise FactError(f"{name}: decodes to {size:#x}, expected "
                                f"{address(item['decoded_size']):#x}")
        proven.streams[start] = stream
        return stream

    for item in facts:
        kind = item["kind"]
        what = item.get("name", item.get("start", kind))
        check_instructions(data, item.get("code", []), what)
        if kind == "stream":
            start = address(item["start"])
            add_stream(start, item["codec"], item["class"], item["name"],
                       f"{address(item['code'][0]['at']):06X}" if item.get("code") else None,
                       item)
        elif kind == "table":
            table, refs = read_table(data, item)
            proven.tables.append(table)
            for start, ref, spec in refs:
                add_stream(start, spec["codec"], spec["class"],
                           spec["name"].format(addr=f"{start:06X}"), ref)
        elif kind == "block":
            start, end = address(item["start"]), address(item["end"])
            if not 0 <= start < end <= len(data):
                raise FactError(f"{item['name']}: block {start:06X}-{end:06X} is not inside "
                                f"the image")
            if item["class"] == "padding" and set(data[start:end]) != {item.get("fill")}:
                raise FactError(f"{item['name']}: {start:06X}-{end:06X} is not one run of the "
                                f"byte fill gives")
            proven.blocks.append(Block(start, end, item, block_pointers(data, item, start, end)))
        elif kind == "tree":
            proven.blocks.append(read_tree(data, item))
        elif kind == "indirect":
            proven.indirect.append(item)
        elif kind == "entry":
            if not item.get("code"):
                raise FactError("an entry fact needs the instructions that use it (code)")
            for target in entry_targets(item):
                if target & 1 or not 0 <= target < len(data):
                    raise FactError(f"entry {target:06X} is odd or outside the image")
            proven.entries.append(item)
        elif kind == "operand":
            at = address(item["at"])
            check_instructions(data, [item], f"operand at {at:06X}")
            if at in proven.operands:
                raise FactError(f"two operand facts at {at:06X}")
            proven.operands[at] = item
        elif kind == "expr":
            proven.exprs.append(item)
        elif kind == "align":
            proven.aligns.append(item)
        else:
            raise FactError(f"unknown fact kind {kind!r}")

    _measure_formats(data, proven)
    ranges = proven.ranges()
    for (s1, e1), (s2, e2) in zip(ranges, ranges[1:]):
        if s2 < e1:
            raise FactError(f"facts overlap: {s1:06X}-{e1:06X} and {s2:06X}-{e2:06X}")
    for table in proven.tables:
        for target, label, index, _ in table.code:
            inside = next(((s, e) for s, e in ranges if s <= target < e), None)
            if target & 1 or not 0 <= target < len(data) or inside:
                if table.fact.get("invalid") != "stale":
                    where = (f"inside {inside[0]:06X}-{inside[1]:06X}" if inside
                             else "odd" if target & 1 else "outside the image")
                    raise FactError(f"{label} points at {target:06X}, {where}")
                if index not in table.stale:
                    table.stale.append(index)
                continue
            proven.code.append((target, label))
        table.stale.sort()
    for tree in proven.blocks:
        for a, b in getattr(tree, "outside", []):
            if not any(s <= a and b <= e and (s, e) != (tree.start, tree.end) for s, e in ranges):
                raise FactError(f"{tree.fact['name']}: the node {a:06X}-{b:06X} past its end "
                                f"is in no other fact")
    return proven


def indirect_targets(fact: dict) -> list[int]:
    return [address(t) for t in fact["targets"]]


def entry_targets(fact: dict) -> list[int]:
    return [address(t) for t in fact["at"]]


def verify_entry(data: bytes, fact: dict, records) -> None:
    """Re-check an entry fact's variable against the final chain."""
    slot = tuple("," + s for s in fact.get("slot", []))
    if not slot:
        return
    listed = {address(item["at"]) for item in fact["code"]}
    written = set()
    for r in records:
        if not r.operands.endswith(slot) or r.mnemonic.startswith(("CMP", "TST")):
            continue
        if r.address not in listed:
            raise FactError(f"{r.address:06X} writes {fact['slot'][0]}: {r.mnemonic} {r.operands}")
        source = r.operands.partition(",")[0]
        if r.mnemonic != "MOVE.L" or not source.startswith("#$"):
            raise FactError(f"{r.address:06X} does not write an address: {r.mnemonic} {r.operands}")
        written.add(int(source[2:], 16))
    if written != set(entry_targets(fact)):
        raise FactError(f"{fact['slot'][0]} receives "
                        f"{', '.join(f'{a:06X}' for a in sorted(written)) or 'nothing'}, "
                        f"not the addresses of the entry fact")


def verify_indirect(data: bytes, fact: dict, records) -> None:
    """Re-check an indirect fact against the bytes and the final chain."""
    jump, register = address(fact["jump"]), fact["register"]
    found = instruction_text(data, jump)
    if found != f"JMP ({register})":
        raise FactError(f"{jump:06X} is {found}, not JMP ({register})")
    check_instructions(data, fact["loads"], f"loads of {register} for {jump:06X}")
    loads = {address(item["at"]) for item in fact["loads"]}
    slot = fact.get("slot", [])
    writers = {address(a) for a in fact.get("slot_writers", [])}
    guarded = [(address(a), address(b)) for a, b in fact["guarded"]]
    low, high = (address(a) for a in fact["body"])
    entries = {address(a) for a in fact["entries"]}
    for r in records:
        if slot and r.operands.endswith(tuple("," + s for s in slot)):
            if r.address not in writers or r.operands != f"{register},{slot[0]}":
                raise FactError(f"{r.address:06X} writes {slot[0]}: {r.mnemonic} {r.operands}")
        inside = any(a <= r.address < b for a, b in guarded)
        if inside and r.operands.endswith("," + register) and r.address not in loads:
            raise FactError(f"{r.address:06X} writes {register} where it must hold a target")
        if (r.target is not None and low <= r.target < high
                and not low <= r.address < high and r.address not in entries):
            raise FactError(f"{r.address:06X} enters the body {low:06X}-{high:06X} "
                            f"at {r.target:06X}")
