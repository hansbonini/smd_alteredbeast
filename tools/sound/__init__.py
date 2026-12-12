"""Sound driver detection, extraction and music data tools.

Detection matches the byte signatures documented in docs/sound_drivers;
extraction traces 68000 upload loops or captures Z80 RAM in the emulator;
`smps` parses Sonic 1 style SMPS songs; `mucom68k` measures MUCOM 68000
songs and sound effects (`FORMATS` maps a format name to its parser);
`vgm` writes and validates VGM files.

The names below are loaded from their modules when first used.
"""

from tools.common.lazy import on_demand

_MODULES = {
    "scanner": ("scan_rom", "detect_z80_bus_requests", "detect_z80_ram_pointers"),
    "driver_db": ("build_database", "best_hits", "detect_drivers",
                  "find_driver_by_signature", "parse_driver_doc"),
    "extract": ("extract_z80_blobs", "extract_uploads", "trace_upload",
                "capture_z80_image", "locate_in_rom"),
    "analyze": ("analyze_blob", "analyze_rom", "disassemble_blob", "extract_strings",
                "find_data_references", "find_subroutines", "identify_sections"),
    "vgm": ("VgmWriter", "VgmError", "read_vgm"),
    "smps": ("SmpsError", "parse_sequence", "parse_note", "parse_track", "parse_song",
             "parse_smps_header", "find_sequences_in_blob"),
    "mucom68k": ("FORMATS", "Layout", "MucomError", "effect_layout", "song_layout"),
}

__getattr__, __all__ = on_demand(__name__, _MODULES)
