"""68000 and Z80 disassembler toolkit, plus disassembly project tooling.

Public surface:
    from tools.disassembler.api import decode, decode_range, select_backend
    from tools.disassembler.records import DecodedInstruction, format_line, to_dict

Project tooling (checksum, macros, structs, layout, build-match) is also
available here, migrated from the former tools.disassembly package:
    from tools.disassembler import build_match, Macro, Struct, layout_report

The legacy ``disassembler`` module is kept for backwards compatibility.
"""

from tools.common import (compute_checksum, first_difference, read_checksum,
                          repair_checksum, show_hex, verify_checksum)

from tools.common.lazy import on_demand

from .api import (
    CPU_ALIASES,
    DEFAULT_CPU,
    DecodeResult,
    DisassemblerError,
    decode,
    decode_range,
    list_backends,
    select_backend,
)
from .records import DecodedInstruction, format_line, make_record, to_dict

from .sweep import sweep, sweep_detailed, SweepResult, m68k_vector_entries

# Disassembly project tooling (migrated from tools/disassembly), loaded on demand.
_MODULES = {
    "common": ("DisassemblyError", "LayoutError", "MacroError", "StructError"),
    "macros": ("Macro", "catalogue", "emitted_bytes", "is_byte_neutral", "verify"),
    "structs": ("Field", "Struct", "equates", "emitted_bytes as struct_bytes",
                "verify as verify_struct"),
    "project": ("CATEGORIES", "group", "layout_report", "validate_function",
                "validate_unique"),
    "ci": ("build_match", "checksum_stage", "ci_report", "negative_test"),
    "symbols": ("build_symbol_table", "resolve", "invert"),
    "xref": ("collect_xrefs", "callers_of", "auto_labels"),
    "rommap": ("coverage", "gaps", "overlaps"),
    "audit": ("CHECKLIST", "run_checklist", "summarize_coverage"),
    "cdl_project": ("regions_from_cdl", "suggest_functions", "entries_from_cdl",
                    "data_only_ranges"),
}
__getattr__, _on_demand = on_demand(__name__, _MODULES)

__all__ = [
    "CPU_ALIASES", "DEFAULT_CPU", "DecodeResult", "DisassemblerError",
    "decode", "decode_range", "first_difference", "format_line",
    "list_backends", "make_record", "select_backend", "to_dict",
    "DecodedInstruction",
    "DisassemblyError", "LayoutError", "MacroError", "StructError",
    "show_hex",
    "compute_checksum", "read_checksum", "repair_checksum", "verify_checksum",
    "Macro", "catalogue", "emitted_bytes", "is_byte_neutral", "verify",
    "Field", "Struct", "equates", "struct_bytes", "verify_struct",
    "CATEGORIES", "group", "layout_report", "validate_function",
    "validate_unique",
    "build_match", "checksum_stage", "ci_report", "negative_test",
    "sweep", "sweep_detailed", "SweepResult", "m68k_vector_entries",
    "build_symbol_table", "resolve", "invert", "auto_labels",
    "collect_xrefs", "callers_of",
    "coverage", "gaps", "overlaps",
    "CHECKLIST", "run_checklist", "summarize_coverage",
    "regions_from_cdl", "suggest_functions", "entries_from_cdl",
    "data_only_ranges",
]
