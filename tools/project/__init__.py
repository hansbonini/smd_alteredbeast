"""Disassembly projects: declared facts, the master map, the build gate.

A project is a folder with one project.yaml (the pinned ROM identity, the
evidence scenarios, the facts learned by reading the code, the build paths,
and the generated map and symbols), the source tree and its evidence.
Everything that checks, maps, assembles or compares is generic and lives
here; the project holds only data.

    from tools.project import Project, build_map, build, negative

    project = Project.load("projects/my-game")
    rom = project.load_rom("game.bin")
    rommap = build_map(project, rom)
"""

from .assets import check_assets, resolve_assets
from .build import Outcome, build, check_streams, check_symbols, gate, negative
from .compare import build_oracle, compare, run_compare
from .errors import FactError, MapError, ProjectError
from .evidence import record, scenarios, write_inputs
from .facts import Proven, Stream, Table, measure_stream, prove, read_table, verify_indirect
from .generate import GenerateError, Plan, generate
from .project import Project, owner, regions_of
from .recon import build_map, chain, validate
from .rename import rename

__all__ = [
    "Outcome", "build", "check_streams", "check_symbols", "gate", "negative",
    "build_oracle", "compare", "run_compare",
    "record", "scenarios", "write_inputs",
    "FactError", "MapError", "ProjectError",
    "Proven", "Stream", "Table", "measure_stream", "prove", "read_table", "verify_indirect",
    "GenerateError", "Plan", "generate", "rename",
    "Project", "owner", "regions_of",
    "build_map", "chain", "validate",
]
