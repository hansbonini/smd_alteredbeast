"""Shared primitives for the codec collection.

Everything here is deterministic and integer only. No floating point, no host
paths, no timestamps. Byte strings are the only input and output.
"""

from tools.common import ToolError


class CodecError(ToolError):
    """Base class for all codec failures."""


class CodecNotFound(CodecError):
    """A name was looked up that is not registered."""


class CodecNotImplemented(CodecError):
    """A documented codec has no decoder or encoder in this build."""


class DecodeError(CodecError):
    """A compressed stream is malformed or truncated."""


class EncodeError(CodecError):
    """An input cannot be represented by this codec's encoder."""


def copy_dist(out, distance, count):
    """Append count bytes from distance bytes back, allowing overlap.

    This mirrors the reference sliding-window copy: indices before the start of
    the output are filled with zero bytes, and overlapping references read from
    bytes that were appended earlier in this same call. A non-positive distance
    is an error because it has no meaning in any documented format.
    """
    if distance <= 0:
        raise DecodeError("back-reference distance must be positive")
    if count < 0:
        raise DecodeError("back-reference count must not be negative")
    base = len(out) - distance
    for index in range(count):
        at = base + index
        if at < 0:
            out.append(0)
        else:
            out.append(out[at])


def u16be(data, pos):
    if pos + 2 > len(data):
        raise DecodeError("unexpected end of input while reading a word")
    return (data[pos] << 8) | data[pos + 1]


def u16le(data, pos):
    if pos + 2 > len(data):
        raise DecodeError("unexpected end of input while reading a word")
    return data[pos] | (data[pos + 1] << 8)


def u32be(data, pos):
    if pos + 4 > len(data):
        raise DecodeError("unexpected end of input while reading a longword")
    return ((data[pos] << 24) | (data[pos + 1] << 16)
            | (data[pos + 2] << 8) | data[pos + 3])


def u32le(data, pos):
    if pos + 4 > len(data):
        raise DecodeError("unexpected end of input while reading a longword")
    return (data[pos] | (data[pos + 1] << 8) | (data[pos + 2] << 16)
            | (data[pos + 3] << 24))


def be16(value):
    return bytes(((value >> 8) & 0xFF, value & 0xFF))


def le16(value):
    return bytes((value & 0xFF, (value >> 8) & 0xFF))


def be32(value):
    return bytes(((value >> 24) & 0xFF, (value >> 16) & 0xFF,
                  (value >> 8) & 0xFF, value & 0xFF))


MAX_OUTPUT_BYTES = 8 * 1024 * 1024


def guard_output(namespace):
    """Refuse a decompressed stream that grows past the safety limit.

    Call with locals() at the top of an unbounded decoder loop. Only mutable
    bytearrays are inspected, so a large input buffer is never mistaken for a
    runaway output.
    """
    for value in namespace.values():
        if isinstance(value, bytearray) and len(value) > MAX_OUTPUT_BYTES:
            raise DecodeError("decompressed output exceeds %d bytes"
                              % MAX_OUTPUT_BYTES)


class Reader:
    """Sequential byte reader with an optional exclusive end bound."""

    def __init__(self, data, pos=0, end=None):
        self.data = data
        self.pos = pos
        self.end = len(data) if end is None else min(end, len(data))

    def byte(self):
        if self.pos >= self.end:
            raise DecodeError("unexpected end of input at byte %d" % self.pos)
        value = self.data[self.pos]
        self.pos += 1
        return value

    def soft_byte(self):
        """Like byte but returns zero at the end, matching reference decoders."""
        if self.pos >= self.end:
            return 0
        value = self.data[self.pos]
        self.pos += 1
        return value

    def take(self, count):
        if self.pos + count > self.end:
            raise DecodeError("unexpected end of input while reading %d bytes" % count)
        chunk = self.data[self.pos:self.pos + count]
        self.pos += count
        return chunk

    def eof(self):
        return self.pos >= self.end

    def remaining(self):
        return self.end - self.pos
