"""Nine-bit colour words and palette lines.

A Mega Drive colour word is `BBB0GGG0RRR0`: blue in bits nine to eleven,
green in bits five to seven, red in bits one to three. Each channel has three
bits, so the scaling to eight bits is a pinned integer rule.
"""

from .errors import FormatError

COLOURS_PER_LINE = 16
PALETTE_LINES = 4
PALETTE_WORDS = COLOURS_PER_LINE * PALETTE_LINES


def pack_colour(red, green, blue):
    for name, value in (("red", red), ("green", green), ("blue", blue)):
        if not 0 <= value <= 7:
            raise FormatError(name + " outside 0 to 7")
    return (blue << 9) | (green << 5) | (red << 1)


def unpack_colour(word):
    if not 0 <= word <= 0xFFFF:
        raise FormatError("colour word outside 16 bits")
    return ((word >> 1) & 7, (word >> 5) & 7, (word >> 9) & 7)


def three_to_eight(value):
    if not 0 <= value <= 7:
        raise FormatError("channel outside 0 to 7")
    return (value * 255 + 3) // 7


def compact_colour(word):
    """The nine-bit `BBBGGGRRR` form used inside the video chip."""
    return (((word & 0xE00) >> 3) | ((word & 0x0E0) >> 2)
            | ((word & 0x00E) >> 1))


def pack_palette(words):
    if len(words) > PALETTE_WORDS:
        raise FormatError("palette holds at most %d words" % PALETTE_WORDS)
    return b"".join(bytes((word >> 8, word & 0xFF)) for word in words)


def unpack_palette(data):
    if len(data) % 2:
        raise FormatError("palette length must be even")
    return [((data[index] << 8) | data[index + 1])
            for index in range(0, len(data), 2)]


def palette_address(line, index):
    if not 0 <= line < PALETTE_LINES or not 0 <= index < COLOURS_PER_LINE:
        raise FormatError("palette line or index outside range")
    return (line * COLOURS_PER_LINE + index) * 2


def palette_from_words(words):
    """Colour words to eight-bit RGB triples (bits above the channels ignored)."""
    return [tuple(three_to_eight(channel) for channel in unpack_colour(word & 0x0EEE))
            for word in words]


def default_palette():
    """Sixteen-entry grey ramp used when no external palette is supplied."""
    ramp = (0x00, 0x22, 0x44, 0x66, 0x88, 0xAA, 0xCC, 0xEE,
            0x11, 0x33, 0x55, 0x77, 0x99, 0xBB, 0xDD, 0xFF)
    return [(value, value, value) for value in ramp]
