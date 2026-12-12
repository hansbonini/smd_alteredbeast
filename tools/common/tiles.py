"""Packed tile formats and the tile-sheet preview.

Two rules are declared once and used everywhere: a tile is eight by eight
pixels, and the high bits of each byte describe the leftmost pixel in that
byte. Bytes per tile is eight times the bit depth.
"""

from .errors import FormatError
from .palette import default_palette
from .png import write_png

SUPPORTED_BPP = (1, 2, 4, 8)


def bytes_per_tile(bpp):
    if bpp not in SUPPORTED_BPP:
        raise FormatError("unsupported bit depth %r" % bpp)
    return 8 * bpp


def pixels_per_byte(bpp):
    if bpp not in SUPPORTED_BPP:
        raise FormatError("unsupported bit depth %r" % bpp)
    return 8 // bpp


def decode_tile(tile, bpp=4):
    """Decode one tile into eight rows of eight colour indices."""
    size = bytes_per_tile(bpp)
    if len(tile) != size:
        raise FormatError("a %dbpp tile is exactly %d bytes" % (bpp, size))
    per_byte = pixels_per_byte(bpp)
    mask = (1 << bpp) - 1
    rows = []
    for row in range(8):
        line = []
        for column in range(8 // per_byte):
            byte = tile[row * (8 // per_byte) + column]
            for position in range(per_byte):
                shift = 8 - bpp * (position + 1)
                line.append((byte >> shift) & mask)
        rows.append(line)
    return rows


def encode_tile(rows, bpp=4):
    """Encode eight rows of eight indices back into one tile."""
    if len(rows) != 8 or any(len(line) != 8 for line in rows):
        raise FormatError("expected an eight by eight index grid")
    per_byte = pixels_per_byte(bpp)
    mask = (1 << bpp) - 1
    out = bytearray()
    for line in rows:
        for group in range(8 // per_byte):
            byte = 0
            for position in range(per_byte):
                value = line[group * per_byte + position]
                if not 0 <= value <= mask:
                    raise FormatError("pixel index outside 0 to %d" % mask)
                byte |= value << (8 - bpp * (position + 1))
            out.append(byte)
    return bytes(out)


def tile_count(data, bpp=4):
    return len(data) // bytes_per_tile(bpp)


def decode_tiles(data, bpp=4):
    size = bytes_per_tile(bpp)
    if len(data) % size:
        raise FormatError("tile data length must be a multiple of %d" % size)
    return [decode_tile(data[start:start + size], bpp)
            for start in range(0, len(data), size)]


def encode_tiles(grids, bpp=4):
    return b"".join(encode_tile(grid, bpp) for grid in grids)


def roundtrip_tiles(data, bpp=4):
    """Decode and re-encode a tile block, proving the nibble convention."""
    return encode_tiles(decode_tiles(data, bpp), bpp)


def sheet_geometry(count, per_row=16, scale=1):
    """Return width, height and row count for a tile sheet."""
    if per_row <= 0 or scale <= 0:
        raise FormatError("per_row and scale must be positive")
    rows = (count + per_row - 1) // per_row
    return per_row * 8 * scale, rows * 8 * scale, rows


def render_sheet(data, palette=None, per_row=16, scale=1, bpp=4):
    """Render tiles into an RGB PNG byte string (no external dependencies)."""
    grids = decode_tiles(data, bpp)
    palette = palette or default_palette()
    palette_size = len(palette)
    width, height, rows = sheet_geometry(len(grids), per_row, scale)
    blank = [[0] * 8] * 8
    scanlines = []
    for row in range(rows):
        for pixel_row in range(8):
            line = bytearray()
            for column in range(per_row):
                index = row * per_row + column
                grid = grids[index] if index < len(grids) else blank
                for value in grid[pixel_row]:
                    line.extend(bytes(palette[value % palette_size]) * scale)
            scanlines.extend([bytes(line)] * scale)
    return write_png(width, height, scanlines)
