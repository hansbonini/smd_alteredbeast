"""Mega Drive emulation harness.

``libretro``, ``cdl``, ``debug``, ``video``, ``verify``, ``ci``: the headless
harness around the Genesis Plus GX core with CPU hooks, used for real game
runs, disassembly evidence, build-match gates and CI verification.

Importing this package never loads the native DLL; that happens when a
``LibretroCore`` is constructed.
"""
from tools.common import CDL_ROM_DATA_READ, CDL_ROM_EXECUTED, first_difference

from .cdl import CdlMap, CdlRecorder, CdlReport
from .debug import Breakpoint, DebugSession, Hit, Watchpoint
from .libretro import Geometry, HookEvent, LibretroCore, LibretroError, list_roms
from .verify import BuildResult, RunTrace, compare_traces, run_trace
from .audio_dump import AudioCapture
from .input_replay import InputRecorder

__all__ = [
    "first_difference",
    "CDL_ROM_DATA_READ", "CDL_ROM_EXECUTED", "CdlMap", "CdlRecorder", "CdlReport",
    "Breakpoint", "DebugSession", "Hit", "Watchpoint",
    "Geometry", "HookEvent", "LibretroCore", "LibretroError", "list_roms",
    "BuildResult", "RunTrace", "compare_traces", "run_trace",
]
