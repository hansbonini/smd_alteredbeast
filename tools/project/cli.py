"""Command line for disassembly projects.

    python -m tools.project.cli check PROJECT ROM          identity and every fact
    python -m tools.project.cli recon PROJECT ROM [--check] write the map (or compare)
    python -m tools.project.cli build PROJECT ROM [--negative]
    python -m tools.project.cli generate PROJECT ROM [--adopt] [--dry-run]
    python -m tools.project.cli rename PROJECT ROM OLD NEW
    python -m tools.project.cli compare PROJECT ROM [--reference LISTING]
                                [--dialect ida|plain] [--fixup NAME ...] [--no-fixups]
    python -m tools.project.cli inputs PROJECT [--check] [--scenario NAME ...]
    python -m tools.project.cli evidence PROJECT ROM [--scenario NAME ...]
    python -m tools.project.cli args PROJECT ROM ROUTINE [--register REG ...]
                                [--call-depth N] [--json]
    python -m tools.project.cli probe PROJECT ROM [--scenario NAME ...] [--entry ROUTINE ...]
                                [--register REG ...] [--reads] [--read-ignore ROUTINE ...]
                                [--verify ROUTINE=CODEC[:SRC:DST] ...] [--dma] [--frames N]
    python -m tools.project.cli scan PROJECT ROM [--codec NAME ...] [--decoder ROUTINE=CODEC ...]
                                [--min-output N] [--all] [--drafts] [--json]

PROJECT is the folder holding project.yaml. ROM is the user's own dump; it is
refused before anything else unless it is the pinned image. Exit status 0 on
success, 1 when a check or the gate fails, 2 on a usage error.
"""

from __future__ import annotations

import argparse
import json
import sys

from . import arguments, probe, scan
from .assets import check_assets
from .build import build, negative
from .compare import run_compare, summary
from .errors import ProjectError
from .evidence import record, write_inputs
from .facts import prove
from .generate import generate
from .project import Project
from .recon import build_map
from .rename import rename


def cmd_check(args) -> int:
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    proven = prove(data, project.facts)
    streams = proven.streams.values()
    print(f"identity ok; {len(project.facts)} facts hold: {len(proven.tables)} tables, "
          f"{len(proven.streams)} streams ({sum(s.end - s.start for s in streams)} bytes), "
          f"{len(proven.blocks)} blocks and trees "
          f"({sum(b.end - b.start for b in proven.blocks)} bytes), "
          f"{len(proven.indirect)} indirect jumps (checked against the chain by recon)")
    written = len(proven.operands) + len(proven.exprs) + len(proven.aligns)
    if written and "map" not in project.generated:
        print(f"{written} expression facts not checked: they need the map (run recon)")
    elif written:
        from .expressions import verify_expressions
        problems = verify_expressions(project, data)
        if problems:
            for problem in problems:
                print(f"EXPRESSION FAILS: {problem}")
            return 1
        print(f"{written} expression facts equal the dump")
    if "map" in project.generated:
        files, count, problems = check_assets(project, data)
        if problems:
            for problem in problems:
                print(f"ASSET FAILS: {problem}")
            return 1
        print(f"{files} binary files, {count} assets round-trip")
    return 0


def cmd_recon(args) -> int:
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    rommap = json.loads(json.dumps(build_map(project, data)))  # plain lists and dicts
    stats = rommap["stats"]
    summary = (f"{len(rommap['regions'])} regions, {stats['instructions']} instructions "
               f"({stats['code_bytes']} bytes), {stats['functions']} functions, "
               f"{stats['jump_tables']} jump tables, unresolved {stats['indirect_unresolved']}, "
               f"overlaps dropped {len(stats['dropped_overlaps'])}")
    if args.check:
        if "map" not in project.generated or project.read_map(data) != rommap:
            print(f"MAP OUT OF DATE: the map in {project.file} differs from the evidence "
                  f"and facts")
            return 1
        print(f"map up to date: {summary}")
        return 0
    project.write_generated(map=rommap)
    print(summary)
    return 0


def cmd_build(args) -> int:
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    outcome = build(project, data)
    print(outcome.message)
    if not outcome.ok:
        return 1
    if args.negative and outcome.edits:
        print("negative test skipped: assets were edited")
    elif args.negative:
        result = negative(project, data)
        print(result.message)
        return 0 if result.ok else 1
    return 0


def cmd_generate(args) -> int:
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    plan = generate(project, data, adopt=args.adopt, dry_run=args.dry_run)
    verb = "would write" if args.dry_run else "wrote"
    print(f"{verb} {len(plan.files)} files ({len(plan.created)} new units, "
          f"{len(plan.refreshed)} pristine units refreshed), removed {len(plan.delete)} "
          f"pristine units and {len(plan.removed)} other files, adopted {plan.adopted}; {plan.instructions} instructions rendered, "
          f"{plan.fallbacks} raw-word fallbacks")
    if plan.blobs or plan.kept:
        kept = f": {', '.join(plan.kept)}" if plan.kept else ""
        print(f"{verb} {len(plan.blobs)} data and asset files; kept {len(plan.kept)} edited "
              f"by hand{kept}")
    if not args.dry_run and (plan.files or plan.blobs):
        print("prove it: python -m tools.project.cli build PROJECT ROM")
    return 0


def cmd_rename(args) -> int:
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    print(rename(project, data, args.old, args.new))
    return 0


def cmd_compare(args) -> int:
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    fixups = [] if args.no_fixups else args.fixup
    oracle, report = run_compare(project, data, args.reference, args.dialect, fixups)
    fixes = ", ".join(f"{name} x{count}" for name, count in oracle["fixups"].items()) or "none"
    verb = "rebuilds" if args.reference else "rebuilt"
    print(f"reference {oracle['reference']} {verb} {oracle['sha1']} ({oracle['dialect']} dialect, "
          f"fixups: {fixes}); {oracle['code_bytes']} code bytes, "
          f"{len(oracle['instruction_starts'])} instructions, "
          f"{len(oracle['subroutines'])} subroutines, {len(oracle['labels'])} labels")
    print(summary(report))
    return 0


def cmd_inputs(args) -> int:
    project = Project.load(args.project)
    result = write_inputs(project, check=args.check, only=args.scenario)
    if args.check:
        if result.stale:
            print(f"INPUTS OUT OF DATE: {', '.join(result.stale)}")
            return 1
        print(f"inputs up to date: {len(result.unchanged)} scenarios")
        return 0
    print(f"wrote {len(result.written)} input files"
          + (f" ({', '.join(result.written)})" if result.written else "")
          + f", {len(result.unchanged)} unchanged")
    return 0


def cmd_evidence(args) -> int:
    project = Project.load(args.project)
    project.load_rom(args.rom)
    write_inputs(project, only=args.scenario)
    results = record(project, args.rom, only=args.scenario)
    print(f"recorded {len(results)} CDL maps; refresh the map: "
          f"python -m tools.project.cli recon PROJECT ROM")
    return 0


def cmd_args(args) -> int:
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    result = arguments.routine_arguments(project, data, args.routine, args.register,
                                         args.call_depth)
    if args.json:
        print(json.dumps(arguments.as_json(result), indent=1))
    else:
        print(arguments.summary(result))
    return 0


def cmd_probe(args) -> int:
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    results = probe.run_probes(project, args.rom, data, only=args.scenario,
                               entries=args.entry, registers=args.register,
                               reads=args.reads, ignore=args.read_ignore, frames=args.frames,
                               verify=args.verify, dma=args.dma)
    print(probe.summary(results, probe.Namer(project, data), args.shown))
    return 0


def cmd_scan(args) -> int:
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    result = scan.scan(project, data, codecs=args.codec, decoders=args.decoder,
                       min_output=args.min_output, include_loose=args.all)
    if args.json:
        print(json.dumps(scan.as_json(result), indent=1))
    else:
        print(scan.summary(result, data, drafts=args.drafts))
    return 0


def cmd_shift(args) -> int:
    from .shift import compare_runs, reference_image, scenario_runs, shifted_image
    project = Project.load(args.project)
    data = project.load_rom(args.rom)
    points = []
    for text in args.at:
        start, _, count = text.partition(":")
        try:
            points.append((int(start, 0), int(count, 0)))
        except ValueError:
            raise ProjectError(f"--at {text!r}: expected START:COUNT") from None
    image = shifted_image(project, data, points)
    runs = scenario_runs(project, args.scenario, args.frames)
    differences = compare_runs(reference_image(data, len(image)), image, runs)
    if differences:
        for item in differences:
            print(f"DIFFERS: {item.scenario} {item.kind} from frame {item.frame}")
        return 1
    print(f"IDENTICAL: {len(runs)} scenarios, {sum(r[2] for r in runs)} frames "
          f"(image {len(image)} bytes, shifted at "
          f"{', '.join(f'{s:06X}+{n}' for s, n in points)})")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools.project.cli", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name, helptext in (("check", "verify the ROM identity and every fact"),
                           ("recon", "build the master map from evidence and facts"),
                           ("build", "assemble the source tree and run the matching gate"),
                           ("generate", "write the generated sources and any new units"),
                           ("rename", "rename a label everywhere, proven by the build"),
                           ("compare", "measure the project against a reference listing"),
                           ("inputs", "write the input files of the declared scenarios"),
                           ("evidence", "replay the scenarios and record their CDL maps"),
                           ("args", "register values at every call to a routine"),
                           ("probe", "replay scenarios with register and ROM read probes"),
                           ("scan", "suggest candidate streams for new facts"),
                           ("shift", "move regions and compare the emulator runs")):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("project")
        if name != "inputs":
            p.add_argument("rom")
        if name == "shift":
            p.add_argument("--at", action="append", required=True, metavar="START:COUNT",
                           help="insert COUNT filler bytes (even) before the region at START "
                                "(repeatable)")
            p.add_argument("--frames", type=int, metavar="N",
                           help="run at most N frames of each scenario")
        if name in ("inputs", "evidence", "probe", "shift"):
            p.add_argument("--scenario", action="append", metavar="NAME",
                           help="only this scenario (repeatable; default: every one)")
        if name == "inputs":
            p.add_argument("--check", action="store_true",
                           help="compare with the stored input files instead of writing them")
        if name == "recon":
            p.add_argument("--check", action="store_true",
                           help="compare with the stored map instead of writing it")
        if name == "build":
            p.add_argument("--negative", action="store_true",
                           help="also prove that a changed instruction fails the gate")
        if name == "generate":
            p.add_argument("--adopt", action="store_true",
                           help="replace generated files written by an older generator and "
                                "mark units that are still as generated as pristine")
            p.add_argument("--dry-run", action="store_true", help="plan only, write nothing")
        if name == "rename":
            p.add_argument("old")
            p.add_argument("new")
        if name == "compare":
            p.add_argument("--reference", metavar="LISTING",
                           help="assemble this listing (it must rebuild the dump) and store "
                                "its oracle; without it the stored oracle is used")
            p.add_argument("--dialect", help="how to read the listing (default: project.yaml "
                                             "reference.dialect, else plain)")
            p.add_argument("--fixup", action="append", metavar="NAME",
                           help="in-memory fixup for a known export defect (repeatable; "
                                "default: project.yaml reference.fixups, else the dialect's)")
            p.add_argument("--no-fixups", action="store_true", help="apply no fixup")
        if name == "args":
            p.add_argument("routine", help="label or address ($8192, 0x8192)")
            p.add_argument("--register", "-r", action="append", metavar="REG",
                           help="register to trace (repeatable or comma list; default A0)")
            p.add_argument("--call-depth", type=int, default=2, metavar="N",
                           help="follow a routine's own callers this many levels (default 2)")
            p.add_argument("--json", action="store_true", help="print the result as JSON")
        if name == "scan":
            p.add_argument("--codec", action="append", metavar="NAME",
                           help="codec to try (repeatable; default: those of the stream facts)")
            p.add_argument("--decoder", action="append", default=[], metavar="ROUTINE=CODEC",
                           help="declare a decoder routine (repeatable; most are inferred)")
            p.add_argument("--min-output", type=int, default=scan.MIN_OUTPUT, metavar="N",
                           help=f"smaller decoded streams are loose unless consumed "
                                f"(default {scan.MIN_OUTPUT})")
            p.add_argument("--all", action="store_true", help="also list loose candidates")
            p.add_argument("--drafts", action="store_true",
                           help="print a fact draft under each consumed candidate")
            p.add_argument("--json", action="store_true", help="print the result as JSON")
        if name == "probe":
            p.add_argument("--entry", action="append", default=[], metavar="ROUTINE",
                           help="log the registers at this routine's entry (label or "
                                "address; repeatable)")
            p.add_argument("--register", "-r", action="append", metavar="REG",
                           help="registers to summarise for --entry (default A0; the log "
                                "keeps all)")
            p.add_argument("--reads", action="store_true",
                           help="log every ROM read with the instruction that made it")
            p.add_argument("--read-ignore", action="append", default=[], metavar="PC",
                           help="do not log the reads of this instruction (repeatable)")
            p.add_argument("--verify", action="append", default=[],
                           metavar="ROUTINE=CODEC[:SRC:DST]",
                           help="compare each call of a decoder with the codec (source and "
                                "destination registers, default A0 and A1; repeatable)")
            p.add_argument("--dma", action="store_true",
                           help="log every 68000-to-VDP DMA (source, length, target)")
            p.add_argument("--frames", type=int, metavar="N",
                           help="run at most N frames of each scenario")
            p.add_argument("--shown", type=int, default=16, metavar="N",
                           help="values, callers and spans shown per item (default 16)")
    args = parser.parse_args(argv)
    try:
        return {"check": cmd_check, "recon": cmd_recon, "build": cmd_build,
                "generate": cmd_generate, "rename": cmd_rename,
                "compare": cmd_compare, "inputs": cmd_inputs,
                "evidence": cmd_evidence, "args": cmd_args,
                "probe": cmd_probe, "scan": cmd_scan, "shift": cmd_shift}[args.command](args)
    except ProjectError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
