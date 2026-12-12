# [SMD] Altered Beast [![build](../../actions/workflows/build.yml/badge.svg)](../../actions/workflows/build.yml)

![Static Badge](https://img.shields.io/badge/assembly-68k?label=68k&labelColor=ff0000&color=000000) ![Static Badge](https://img.shields.io/badge/assembly-z80?label=z80&labelColor=0000FF&color=000000) ![Python](https://img.shields.io/badge/python-3.13-3776AB.svg?flat&logo=python&logoColor=white)

This is a disassembly of Altered Beast for Sega Genesis / Sega Mega Drive

It builds the following roms:
| Rom Filename | SHA-1 |
| ------------ | ----- |
| Altered Beast (UE) (REV02) [!] | `38945360D824D2FB9535B4FD7F25B9AA9B32F019` |

The rom is not included: you need your own dump.

## Requirements

- Python 3.13
- Windows x64 for the commands that run the emulator (`evidence`, `shift`)

```
python -m pip install -r requirements.txt
```

Copy your dump to `rom/altered-beast.bin`. Any image with another SHA-1 is refused.
Run every command below from this folder.

## Disassembling

The 68000 code is already in `src/`. The Z80 code, the texts, the graphics and the
other binaries are not: extract them from your dump once after cloning.

```
python -m tools.project.cli generate . rom/altered-beast.bin
```

| Folder | Content | Format |
| ------ | ------- | ------ |
| `src/68k/` | 68000 code, one routine per file | `.asm` |
| `src/z80/` | Z80 code: sound driver and speech players | `.asm` |
| `text/` | texts, in the characters of the tables in `tbl/` | `.asm` |
| `gfx/` | tiles | `.png` |
| `pal/` | palettes | `.asm` |
| `spr/` | animations and their sprites | `.asm` |
| `tilemaps/` | tilemaps, stage block maps and 16x16 blocks | `.bin` |
| `audio/` | songs and effects; speech samples | `.mml`; `.wav` |
| `data/` | every other binary region | `.bin` |

Files you have edited are kept when you run `generate` again. `data/`, `gfx/`, `pal/`, `spr/`, `tilemaps/`, `audio/`,
`text/` and `src/z80/` are ignored by git: keep a copy of what you change there.

### From the rom alone

To redo the whole disassembly:

1. Delete `src/` and, in `project.yaml`, everything from the line
   `# Generated below` to the end. The part above it is written by hand: what was
   learned from the code. Names and comments you added to `src/` are lost, so keep a copy first.
2. Run the steps in order:

```
python -m tools.project.cli inputs .
python -m tools.project.cli evidence . rom/altered-beast.bin
python -m tools.project.cli recon . rom/altered-beast.bin
python -m tools.project.cli generate . rom/altered-beast.bin
```

| Step | What it does |
| ---- | ------------ |
| `inputs` | writes the controller inputs of each test run to `evidence/inputs/` |
| `evidence` | plays them in the emulator and logs which bytes run as code or are read as data |
| `recon` | follows the code from those logs and maps the whole rom in `project.yaml` |
| `generate` | writes `src/` and the folders above |

`evidence` replays 139000 frames and takes hours; the recorded
logs are already in `evidence/cdl/`, so skip it unless you change a scenario.

## Building manually

```
python -m tools.project.cli build . rom/altered-beast.bin
```

It assembles `src/main.asm`, repairs the header checksum and compares the result
with your dump. With nothing edited it prints `MATCH` and writes
`build/altered-beast.bin`.

Edit a file, for example `gfx/Segard_033AAA.png`, and run the same command: it is
converted and compressed again as needed, and the rom is written to
`build/altered-beast-mod.bin`.

To check that the comparison works, `--negative` changes one instruction in a copy
and requires the build to fail:

```
python -m tools.project.cli build . rom/altered-beast.bin --negative
```

Check that nothing depends on a fixed address: insert bytes and compare picture
and sound with the original in the emulator (about three minutes):

```
python -m tools.project.cli shift . rom/altered-beast.bin --at 0xA742:2 --at 0x24000:2
```

The first point comes after the reset routine on purpose. The game draws a new
enemy for one frame with an empty sprite pointer, so it reads the vector table as
a sprite: when the reset vector changes, so does that one stray tile. With the
vector held equal, inserting bytes at `$200` gives the same picture and sound too.

The sound data at `$10000` stays there: the Z80 program selects that 32 KB bank
with constants. The `$FF` bytes before it leave 2878 bytes for code to grow.

## Tests
| Region | Version | Genesis Plus Gx |
| ------ | ------- | --------------- |
| UE     | REV02   | ![Genesis Plus Gx running build](./screenshots/genesisplusgx.gif) |

## Documentation

- [The project file and the commands](./tools/project/README.md)
- The compression formats: [SegaRD](./docs/codecs/rle/segard.md), [SegaMap](./docs/codecs/rle/segamap.md) and [Nemesis](./docs/codecs/huffman/nemesis.md)
- [The sound driver](./docs/sound_drivers/pre-smps-type1.md) and [its MML](./tools/sound/README.md)

`tools/` is a copy with only what this project uses: changes are made in the
repository of the tools, not here.
