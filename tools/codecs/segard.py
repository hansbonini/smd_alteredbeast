"""SegaRD block-mask RLE tiles: decoder and compressor."""

from .common import DecodeError, EncodeError, guard_output
from .registry import REGISTRY

# A mask record costs five bytes, so a byte is worth one from six uses on. Sega's
# own compressor draws the line there too, and writes the records in the order
# of each byte's first position: its streams come out identical.
_WORTH_A_MASK = 6


def _rle_segard_decode(data):
    out = bytearray()
    pos = 0

    def read1():
        nonlocal pos
        if pos >= len(data):
            return None
        value = data[pos]
        pos += 1
        return value

    def read32():
        nonlocal pos
        if pos + 4 > len(data):
            return None
        value = (data[pos] << 24) | (data[pos + 1] << 16) | (data[pos + 2] << 8) | data[pos + 3]
        pos += 4
        return value

    window = bytearray(32)
    while True:
        guard_output(locals())
        count = read1()
        if count is None:
            raise DecodeError("segard: stream ends before its end marker")
        if count & 0x80:         # the routine stops on any negative count
            break
        pattern = 0
        for _ in range(count):
            colour = read1()
            mask = read32()
            if colour is None:
                raise DecodeError("segard: EOF color")
            if mask is None:
                raise DecodeError("segard: EOF mask")
            pattern |= mask
            index = 0
            for bit in range(31, -1, -1):
                if (mask >> bit) & 1:
                    window[index] = colour
                index += 1
        if pattern != 0xFFFFFFFF:
            index = 0
            for bit in range(31, -1, -1):
                if (pattern >> bit) & 1 == 0:
                    value = read1()
                    if value is None:
                        raise DecodeError("segard: EOF literal")
                    window[index] = value
                index += 1
        out.extend(window)
    return bytes(out)


def _rle_segard_encode(data):
    if len(data) % 32:
        raise EncodeError("segard: output length must be a multiple of 32 bytes")
    out = bytearray()
    for start in range(0, len(data), 32):
        tile = data[start:start + 32]
        masked = [value for value in dict.fromkeys(tile) if tile.count(value) >= _WORTH_A_MASK]
        out.append(len(masked))
        for value in masked:
            mask = sum(1 << (31 - at) for at, other in enumerate(tile) if other == value)
            out.append(value)
            out.extend(mask.to_bytes(4, "big"))
        out.extend(value for value in tile if value not in masked)
    out.append(0xFF)  # terminator
    return bytes(out)


REGISTRY.attach("rle-segard", _rle_segard_decode, _rle_segard_encode)
