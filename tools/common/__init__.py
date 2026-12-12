"""Code shared by every tool family.

Generic helpers (byte comparison, hex, hashing, CLI output) and the Mega Drive
formats more than one family reads or writes: ROM header and checksum, tiles,
colour words, name-table and sprite entries, PNG previews, WAV and CDL maps.
Family packages re-export what belongs to their public surface.

    from tools.common import decode_tile, parse_header, first_difference
"""

from .errors import FormatError, ToolError
from .binary import find_all, first_difference, parse_hex, sha1, show_hex
from .cli import parse_int, print_json
from .rom import (CHECKSUM_OFFSET, CHECKSUM_START, HEADER_OFFSETS,
                  compute_checksum, deinterleave, initial_pc, load_rom,
                  parse_header, read_checksum, repair_checksum,
                  validate_header, verify_checksum)
from .palette import (COLOURS_PER_LINE, PALETTE_LINES, PALETTE_WORDS,
                      compact_colour, default_palette, pack_colour,
                      pack_palette, palette_address, palette_from_words,
                      three_to_eight, unpack_colour, unpack_palette)
from .png import Png, read_png, write_indexed_png, write_png
from .tiles import (SUPPORTED_BPP, bytes_per_tile, decode_tile, decode_tiles,
                    encode_tile, encode_tiles, pixels_per_byte, render_sheet,
                    roundtrip_tiles, sheet_geometry, tile_count)
from .nametable import (follow_links, pack_map_word, pack_sprite_entry,
                        sprite_tile_name, unpack_map_word, unpack_sprite_entry,
                        walk_link_chain)
from .wav import read_pcm_wav, read_wav, write_wav
from .text import line_ending, normalize, read_text, text_hash, write_text
from .cdl import (CDL_MAGIC, CDL_ROM_DATA_READ, CDL_ROM_DATA_WRITE,
                  CDL_ROM_EXECUTED, CDL_Z80_EXECUTED, FLAG_NAMES, flag_runs,
                  pack_cdl, read_cdl, unpack_cdl)

__all__ = [
    "ToolError", "FormatError",
    "find_all", "first_difference", "parse_hex", "sha1", "show_hex",
    "parse_int", "print_json",
    "line_ending", "normalize", "read_text", "text_hash", "write_text",
    "CHECKSUM_OFFSET", "CHECKSUM_START", "HEADER_OFFSETS",
    "compute_checksum", "deinterleave", "initial_pc", "load_rom",
    "parse_header", "read_checksum", "repair_checksum", "validate_header",
    "verify_checksum",
    "COLOURS_PER_LINE", "PALETTE_LINES", "PALETTE_WORDS", "compact_colour",
    "default_palette", "pack_colour", "pack_palette", "palette_address",
    "palette_from_words", "three_to_eight", "unpack_colour",
    "unpack_palette",
    "Png", "read_png", "write_indexed_png", "write_png",
    "SUPPORTED_BPP", "bytes_per_tile", "decode_tile", "decode_tiles",
    "encode_tile", "encode_tiles", "pixels_per_byte", "render_sheet",
    "roundtrip_tiles", "sheet_geometry", "tile_count",
    "follow_links", "pack_map_word", "pack_sprite_entry",
    "sprite_tile_name", "unpack_map_word", "unpack_sprite_entry", "walk_link_chain",
    "read_pcm_wav", "read_wav", "write_wav",
    "CDL_MAGIC", "CDL_ROM_DATA_READ", "CDL_ROM_DATA_WRITE",
    "CDL_ROM_EXECUTED", "CDL_Z80_EXECUTED", "FLAG_NAMES", "flag_runs",
    "pack_cdl", "read_cdl", "unpack_cdl",
]
