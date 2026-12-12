"""SegaMap run, copy and count-up RLE for tilemaps: decoder and compressor.

``rle-segamap`` holds name-table words as two byte planes, the high bytes and
then the low bytes; ``rle-segamap-bytes`` is one plane on its own.
"""

from .common import DecodeError, EncodeError, guard_output
from .registry import REGISTRY

_REPEAT, _COPY, _COUNT_UP = 0x80, 0x40, 0x3F      # longest of each command


def _plane(data, pos):
    """(bytes, next position) of one plane; the byte 0 ends it."""
    out = bytearray()
    while True:
        guard_output(locals())
        if pos >= len(data):
            raise DecodeError("segamap: stream ends before its end marker")
        command = data[pos]
        pos += 1
        if command == 0:
            return bytes(out), pos
        count = (command - 1 & 0x3F) + 1
        copy = 0x80 < command <= 0xC0
        need = count if copy else 1
        if pos + need > len(data):
            raise DecodeError("segamap: stream ends inside a command")
        if command <= 0x80:
            out.extend(data[pos:pos + 1] * command)
        elif copy:
            out.extend(data[pos:pos + count])
        else:
            out.extend((data[pos] + step) & 0xFF for step in range(count))
        pos += need


def _pack(plane):
    """The shortest command list: a shortest path over the bytes, from the end."""
    size = len(plane)
    same, up = [1] * size, [1] * size
    for at in range(size - 2, -1, -1):
        if plane[at + 1] == plane[at]:
            same[at] = same[at + 1] + 1
        if plane[at + 1] == (plane[at] + 1) & 0xFF:
            up[at] = up[at + 1] + 1
    cost, step = [0] * (size + 1), [None] * size
    for at in range(size - 1, -1, -1):
        choices = [(2 + cost[at + count], count, kind)
                   for kind, count in (("same", min(same[at], _REPEAT)),
                                       ("up", min(up[at], _COUNT_UP)))]
        choices += [(1 + count + cost[at + count], count, "copy")
                    for count in range(1, min(_COPY, size - at) + 1)]
        cost[at], *step[at] = min(choices, key=lambda choice: (choice[0], -choice[1]))
    out, at = bytearray(), 0
    while at < size:
        count, kind = step[at]
        if kind == "copy":
            out.append(0x80 + count)
            out.extend(plane[at:at + count])
        else:
            out.extend((count if kind == "same" else 0xC0 + count, plane[at]))
        at += count
    out.append(0)
    return bytes(out)


def _segamap_bytes_decode(data):
    return _plane(data, 0)[0]


def _segamap_decode(data):
    high, pos = _plane(data, 0)
    low, _ = _plane(data, pos)
    if len(high) != len(low):
        raise DecodeError("segamap: the planes hold %d and %d bytes" % (len(high), len(low)))
    out = bytearray(2 * len(high))
    out[0::2], out[1::2] = high, low
    return bytes(out)


def _segamap_encode(data):
    if len(data) % 2:
        raise EncodeError("segamap: a map holds whole words")
    return _pack(data[0::2]) + _pack(data[1::2])


REGISTRY.attach("rle-segamap", _segamap_decode, _segamap_encode)
REGISTRY.attach("rle-segamap-bytes", _segamap_bytes_decode, _pack)
