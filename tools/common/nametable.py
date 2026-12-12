"""Name-table words and sprite attribute entries.

Both use the same sixteen-bit layout: priority, palette line, vertical flip,
horizontal flip and an eleven-bit pattern name. A sprite entry adds Y, a size
byte, a link byte and X around that word.
"""

from .errors import FormatError


def pack_map_word(priority=0, palette=0, vflip=0, hflip=0, name=0):
    for label, value, limit in (("priority", priority, 1),
                                ("palette", palette, 3),
                                ("vflip", vflip, 1),
                                ("hflip", hflip, 1),
                                ("name", name, 0x7FF)):
        if not 0 <= value <= limit:
            raise FormatError(label + " outside range")
    return ((priority << 15) | (palette << 13) | (vflip << 12)
            | (hflip << 11) | name)


def unpack_map_word(word):
    if not 0 <= word <= 0xFFFF:
        raise FormatError("map word outside 16 bits")
    return {
        "priority": (word >> 15) & 1,
        "palette": (word >> 13) & 3,
        "vflip": (word >> 12) & 1,
        "hflip": (word >> 11) & 1,
        "name": word & 0x7FF,
    }


def pack_sprite_entry(y, x, width=1, height=1, link=0, **attributes):
    if not 0 <= y <= 0x1FF or not 0 <= x <= 0x1FF:
        raise FormatError("sprite coordinate outside nine bits")
    if not 1 <= width <= 4 or not 1 <= height <= 4:
        raise FormatError("sprite dimensions outside one to four")
    if not 0 <= link <= 0x7F:
        raise FormatError("link outside seven bits")
    size = ((width - 1) << 2) | (height - 1)
    word = pack_map_word(**attributes)
    return (y.to_bytes(2, "big") + bytes((size, link))
            + word.to_bytes(2, "big") + x.to_bytes(2, "big"))


def unpack_sprite_entry(entry):
    if len(entry) != 8:
        raise FormatError("a sprite entry is exactly eight bytes")
    size = entry[2]
    word = int.from_bytes(entry[4:6], "big")
    fields = unpack_map_word(word)
    fields.update({
        "y": int.from_bytes(entry[0:2], "big") & 0x1FF,
        "x": int.from_bytes(entry[6:8], "big") & 0x1FF,
        "width": ((size >> 2) & 3) + 1,
        "height": (size & 3) + 1,
        "link": entry[3] & 0x7F,
    })
    return fields


def follow_links(links):
    """Sprite indices in drawing order from each sprite's link value,
    starting at sprite 0 and refusing a chain that leaves the table or loops."""
    seen = set()
    order = []
    index = 0
    while index != 0 or not order:
        if index >= len(links) or index in seen:
            raise FormatError("broken sprite link chain")
        seen.add(index)
        order.append(index)
        index = links[index]
    return order


def walk_link_chain(table, count=None):
    """Drawing order of a raw sprite attribute table."""
    if count is None:
        count = len(table) // 8
    count = min(count, len(table) // 8)
    return follow_links([table[index * 8 + 3] & 0x7F for index in range(count)])


def sprite_tile_name(base, row, column, height):
    """Sprite tiles are arranged column by column, top to bottom."""
    return base + row + column * height
