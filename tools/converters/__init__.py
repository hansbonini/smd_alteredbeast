"""Reversible Mega Drive asset converters.

A registry of formats from the converters documentation. Each converter turns
bytes into an editable Python value and back, and ``roundtrip`` proves the two
directions agree.

    from tools.converters import to_editable, from_editable, roundtrip

    grid = to_editable("tile4bpp", tile_bytes)
    assert from_editable("tile4bpp", grid) == tile_bytes
"""

from tools.common import (
    bytes_per_tile, compact_colour, decode_tile, decode_tiles, encode_tile,
    encode_tiles, first_difference, pack_colour, pack_map_word, pack_palette,
    pack_sprite_entry, palette_address, parse_hex, read_wav, sheet_geometry,
    show_hex, sprite_tile_name, three_to_eight, tile_count, unpack_colour,
    unpack_map_word, unpack_palette, unpack_sprite_entry, walk_link_chain,
    write_wav)

from tools.common.lazy import on_demand

_MODULES = {
    "common": ("ConverterError", "UnknownConverter", "ConversionError"),
    "registry": ("Converter", "all_converters", "from_editable", "get", "names",
                 "report", "roundtrip", "to_editable", "verify"),
    "text": ("CharMap", "decode_string", "encode_string"),
    "images": ("image_to_tiles", "image_to_plane", "pack_cell", "plane_to_image",
               "tiles_to_image"),
    "bitplane": ("decode_bitplane", "encode_bitplane", "roundtrip_bitplane"),
}
__getattr__, _on_demand = on_demand(__name__, _MODULES)

__all__ = [
    "Converter", "ConverterError", "UnknownConverter", "ConversionError",
    "first_difference", "show_hex", "parse_hex",
    "to_editable", "from_editable", "roundtrip", "verify", "get", "names",
    "all_converters", "report",
    "bytes_per_tile", "decode_tile", "decode_tiles", "encode_tile",
    "encode_tiles", "sheet_geometry", "tile_count",
    "compact_colour", "pack_colour", "pack_palette", "palette_address",
    "three_to_eight", "unpack_colour", "unpack_palette",
    "CharMap", "decode_string", "encode_string", "read_wav", "write_wav",
    "pack_map_word", "pack_sprite_entry", "sprite_tile_name",
    "unpack_map_word", "unpack_sprite_entry", "walk_link_chain",
    "image_to_tiles", "image_to_plane", "pack_cell", "plane_to_image",
    "tiles_to_image", "decode_bitplane", "encode_bitplane",
    "roundtrip_bitplane",
]
