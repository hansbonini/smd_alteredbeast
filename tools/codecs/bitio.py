"""Bit and nibble primitives, faithful ports of the reference helpers.

All readers are MSB-first unless the name says otherwise. Raw byte reads
discard any pending descriptor bits. Reading past the end of the input is a
DecodeError: the reference implementations refill with zero bits, but on the
console the decoder reads whatever bytes follow, so a zero-filled result would
claim a stream that is not in the input.
"""

from .common import DecodeError


def _next(src, pos):
    if pos >= len(src):
        raise DecodeError("unexpected end of input at byte %d" % pos)
    return src[pos]


class MSBBitReader:
    """MSB-first bit reader with byte-at-a-time refill."""

    def __init__(self, src, pos=0):
        self.src = src
        self.pos = pos
        self.buf = 0
        self.avail = 0

    def bit(self):
        if self.avail == 0:
            self.buf = _next(self.src, self.pos)
            self.pos += 1
            self.avail = 8
        self.avail -= 1
        return (self.buf >> self.avail) & 1

    def bits(self, count):
        value = 0
        for _ in range(count):
            value = (value << 1) | self.bit()
        return value

    def read_byte(self):
        self.avail = 0
        value = _next(self.src, self.pos)
        self.pos += 1
        return value

    def position(self):
        return self.pos

    def eof(self):
        return self.pos >= len(self.src) and self.avail == 0


class DescReader:
    """Descriptor-byte reader, MSB-first or LSB-first."""

    def __init__(self, src, pos=0, msb_first=True):
        self.src = src
        self.pos = pos
        self.msb_first = msb_first
        self.desc = 0
        self.left = 0

    def bit(self):
        if self.left == 0:
            self.desc = _next(self.src, self.pos)
            self.pos += 1
            self.left = 8
        if self.msb_first:
            value = self.desc >> 7
            self.desc = (self.desc << 1) & 0xFF
        else:
            value = self.desc & 1
            self.desc >>= 1
        self.left -= 1
        return value

    def byte(self):
        value = _next(self.src, self.pos)
        self.pos += 1
        return value

    def position(self):
        return self.pos


class LSBDescReader(DescReader):
    def __init__(self, src, pos=0):
        DescReader.__init__(self, src, pos, msb_first=False)


class MSBDescReader(DescReader):
    def __init__(self, src, pos=0):
        DescReader.__init__(self, src, pos, msb_first=True)


class MSBWordBitReader:
    """MSB-first bit reader with 16-bit big-endian word refill."""

    def __init__(self, src, pos=0):
        self.src = src
        self.pos = pos
        self.bits_buf = 0
        self.count = 0

    def _refill(self):
        if self.pos + 1 >= len(self.src):
            raise DecodeError("unexpected end of input at byte %d" % self.pos)
        word = (self.src[self.pos] << 8) | self.src[self.pos + 1]
        self.pos += 2
        self.bits_buf = (self.bits_buf | (word << (16 - self.count))) & 0xFFFFFFFF
        self.count += 16

    def peek(self, count):
        if self.count < count:
            self._refill()
        return (self.bits_buf >> (32 - count)) & ((1 << count) - 1)

    def read(self, count):
        value = self.peek(count)
        self.consume(count)
        return value

    def consume(self, count):
        self.bits_buf = (self.bits_buf << count) & 0xFFFFFFFF
        self.count -= count

    def position(self):
        return self.pos


class BitWriter:
    """MSB-first bit writer that flushes complete bytes only."""

    def __init__(self, msb_first=True):
        self.msb_first = msb_first
        self.out = bytearray()
        self.current = 0
        self.used = 0

    def write_bit(self, value):
        if self.msb_first:
            self.current = (self.current << 1) | (value & 1)
        else:
            self.current |= (value & 1) << self.used
        self.used += 1
        if self.used == 8:
            self.out.append(self.current & 0xFF)
            self.current = 0
            self.used = 0

    def write_bits(self, value, count):
        for shift in range(count - 1, -1, -1):
            self.write_bit((value >> shift) & 1)

    def flush(self, pad=0):
        while self.used:
            self.write_bit(pad)
        return bytes(self.out)


class NibbleWriter:
    """Packs nibbles into big-endian longwords, optionally XOR-delta encoded.

    The output buffer is preallocated as ``longwords * 4`` bytes, exactly as in
    the reference helper, so bytes() of an unfinished writer is a full-size,
    zero-filled result: decoders return it only once done() is true, and raise
    when the input ends first. In xor mode each completed longword is XORed into a
    running accumulator, and the accumulator is what gets written.
    """

    def __init__(self, longwords, xor_mode=False):
        self.total = longwords
        self.xor_mode = xor_mode
        self.out = bytearray(longwords * 4)
        self.write_pos = 0
        self.current = 0
        self.nibbles_left = 8
        self.xor_accum = 0

    def done(self):
        return self.total == 0 or self.write_pos >= self.total * 4

    def put_nibble(self, value):
        if self.done():
            return True
        self.current = ((self.current << 4) | (value & 0x0F)) & 0xFFFFFFFF
        self.nibbles_left -= 1
        if self.nibbles_left == 0:
            self._flush()
        return self.done()

    def put_nibble_run(self, value, count):
        for _ in range(count):
            if self.put_nibble(value):
                return True
        return False

    def _flush(self):
        word = self.current
        if self.xor_mode:
            self.xor_accum = (self.xor_accum ^ word) & 0xFFFFFFFF
            word = self.xor_accum
        if self.write_pos + 4 <= len(self.out):
            self.out[self.write_pos:self.write_pos + 4] = bytes(
                ((word >> 24) & 0xFF, (word >> 16) & 0xFF,
                 (word >> 8) & 0xFF, word & 0xFF))
        self.write_pos += 4
        self.current = 0
        self.nibbles_left = 8

    def bytes(self):
        return bytes(self.out)


def build_huff_table_canonical(counts, symbols):
    """Build a 256-slot canonical Huffman lookup table.

    counts is a sequence of nine values indexed by code length (index 0
    unused, lengths 1..8). symbols is the symbol list in canonical order.
    Each returned entry is (bits_used, symbol) for the 8-bit peeked index.
    """
    table = [(0, 0)] * 256
    code = 0
    index = 0
    for length in range(1, 9):
        for _ in range(counts[length]):
            if index >= len(symbols):
                break
            symbol = symbols[index]
            index += 1
            slots = 1 << (8 - length)
            base = code << (8 - length)
            for slot in range(slots):
                if base + slot < 256:
                    table[base + slot] = (length, symbol)
            code += 1
        code <<= 1
    return table


def build_huff_table_pairs(pairs):
    """Build a 256-slot table from (code_length, symbol) pairs.

    Pairs are written sequentially from slot zero; a pair of length L fills
    1 << (8 - L) consecutive slots. Unfilled slots keep bits_used zero, which
    the decoders treat as an invalid code.
    """
    table = [(0, 0)] * 256
    write_pos = 0
    for length, symbol in pairs:
        if not 1 <= length <= 8:
            continue
        for _ in range(1 << (8 - length)):
            if write_pos < 256:
                table[write_pos] = (length, symbol)
                write_pos += 1
    return table
