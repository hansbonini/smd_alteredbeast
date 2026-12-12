---
title: segard
aliases: [segard, SegaRD]
tags: [sega, mega-drive, codec, rle, compression, decompression]
developer: Sega
---

# segard

Block-based mask-and-color RLE for 32-byte graphics rows on the Mega Drive/Genesis.

## Stream layout

The stream is a sequence of blocks, terminated by a count byte of `0xFF`. Each block:

- **Count byte**: number of color/mask pairs in this block.
- **Count × pairs**: each pair consists of:
  - **Color byte** (8 bits).
  - **32-bit mask** (big-endian): each mask bit corresponds to a position in a 32-byte row/window. A set bit (`1`) writes that color at that position.
- **Literal fill**: if the union of all masks is not all ones, one literal byte follows for each remaining zero bit (uncovered position), filling those positions in order.

- **Output**: emit the complete 32-byte window after each block. Blocks always produce multiples of 32 bytes.
- **Terminator**: a count byte of `0xFF` ends the stream.

## Byte signature

The previous signature ended with a typo (`... 2A 9E 9E`) and matched no ROM. The bytes below are copied from the ROM.

Word-aligned, 81 bytes, taken from `Alex Kidd in the Enchanted Castle (U) [!].gen` at `0x1A8A` (inside the routine that starts at `0x1A80`):

```text
70 00 74 00 14 18 67 30 6B 52 53 42 24 4C 16 18 18 18 E1 4C 18 18 48 44 18 18 E1 4C 18 18 80 84
7E 1F E3 8C 64 02 14 83 52 4A 51 CF FF F6 51 CA FF DC 72 FF B1 81 67 10 26 4C 7E 1F D0 80 65 02
16 98 52 4B 51 CF FF F6 2C 4C 2A 9E 2A 9E 2A 9E 2A
```

**`A3` build**: word-aligned, 14 bytes, taken from `Captain America and the Avengers (U) [!].gen` at `0x82A` (inside the routine that starts at `0x81E`). The same routine with the tile buffer in `A3` instead of `A4`, so the bytes differ from the signature above:

```text
70 00 74 00 14 18 67 30 6B 52 53 42 24 4B
```

## Assembly routine

SegaRD decoder (Alex Kidd in the Enchanted Castle). `A4` points to the 32-byte tile buffer at `$CF00` and `A5` to the VDP data port. Each tile starts with a count byte: zero finishes the tile, a negative value ends the stream, and a positive value is followed by `count` fill records (a fill byte plus a 32-bit mask whose set bits receive that byte). When the tile is finished, every byte not covered by any mask is read literally from the stream, and the buffer is written to the VDP with eight `MOVE.L (A6)+,(A5)`.

| Field | Value |
|---|---|
| ROM | `Alex Kidd in the Enchanted Castle (U) [!].gen` |
| Entry point | `0x1A80` |
| Code range | `0x1A80`-`0x1AE7` |

```asm
00001A80: 49F8  LEA      ($CF00).W,A4
00001A84: 4BF9  LEA      ($00C00000).L,A5
00001A8A: 7000  MOVEQ.L  #$00,D0
00001A8C: 7400  MOVEQ.L  #$00,D2
00001A8E: 1418  MOVE.B   (A0)+,D2
00001A90: 6730  BEQ.S    $00001AC2
00001A92: 6B52  BMI.S    $00001AE6
00001A94: 5342  SUBQ.W   #$0001,D2
00001A96: 244C  MOVEA.L  A4,A2
00001A98: 1618  MOVE.B   (A0)+,D3
00001A9A: 1818  MOVE.B   (A0)+,D4
00001A9C: E14C  LSL.W    #$08,D4
00001A9E: 1818  MOVE.B   (A0)+,D4
00001AA0: 4844  SWAP     D4
00001AA2: 1818  MOVE.B   (A0)+,D4
00001AA4: E14C  LSL.W    #$08,D4
00001AA6: 1818  MOVE.B   (A0)+,D4
00001AA8: 8084  OR.L     D4,D0
00001AAA: 7E1F  MOVEQ.L  #$1F,D7
00001AAC: E38C  LSL.L    #$01,D4
00001AAE: 6402  BCC.S    $00001AB2
00001AB0: 1483  MOVE.B   D3,(A2)
00001AB2: 524A  ADDQ.W   #$0001,A2
00001AB4: 51CF  DBF      D7,$00001AAC
00001AB8: 51CA  DBF      D2,$00001A96
00001ABC: 72FF  MOVEQ.L  #$FF,D1
00001ABE: B181  EOR.L    D0,D1
00001AC0: 6710  BEQ.S    $00001AD2
00001AC2: 264C  MOVEA.L  A4,A3
00001AC4: 7E1F  MOVEQ.L  #$1F,D7
00001AC6: D080  ADD.L    D0,D0
00001AC8: 6502  BCS.S    $00001ACC
00001ACA: 1698  MOVE.B   (A0)+,(A3)
00001ACC: 524B  ADDQ.W   #$0001,A3
00001ACE: 51CF  DBF      D7,$00001AC6
00001AD2: 2C4C  MOVEA.L  A4,A6
00001AD4: 2A9E  MOVE.L   (A6)+,(A5)
00001AD6: 2A9E  MOVE.L   (A6)+,(A5)
00001AD8: 2A9E  MOVE.L   (A6)+,(A5)
00001ADA: 2A9E  MOVE.L   (A6)+,(A5)
00001ADC: 2A9E  MOVE.L   (A6)+,(A5)
00001ADE: 2A9E  MOVE.L   (A6)+,(A5)
00001AE0: 2A9E  MOVE.L   (A6)+,(A5)
00001AE2: 2A9E  MOVE.L   (A6)+,(A5)
00001AE4: 60A4  BRA.S    $00001A8A
00001AE6: 4E75  RTS
```

### Variant: `A3` build

The same decoder, instruction for instruction, with the 32-byte tile buffer addressed through `A3` (at `$FFF7A0` in Captain America and the Avengers) instead of `A4`. This build is the one found in most titles.

| Field | Value |
|---|---|
| ROM | `Captain America and the Avengers (U) [!].gen` |
| Entry point | `0x81E` |
| Code range | `0x81E`-`0x887` |

```asm
0000081E: 47F9  LEA      ($00FFF7A0).L,A3
00000824: 4BF9  LEA      ($00C00000).L,A5
0000082A: 7000  MOVEQ.L  #$00,D0
0000082C: 7400  MOVEQ.L  #$00,D2
0000082E: 1418  MOVE.B   (A0)+,D2
00000830: 6730  BEQ.S    $00000862
00000832: 6B52  BMI.S    $00000886
00000834: 5342  SUBQ.W   #$0001,D2
00000836: 244B  MOVEA.L  A3,A2
00000838: 1618  MOVE.B   (A0)+,D3
0000083A: 1818  MOVE.B   (A0)+,D4
0000083C: E14C  LSL.W    #$08,D4
0000083E: 1818  MOVE.B   (A0)+,D4
00000840: 4844  SWAP     D4
00000842: 1818  MOVE.B   (A0)+,D4
00000844: E14C  LSL.W    #$08,D4
00000846: 1818  MOVE.B   (A0)+,D4
00000848: 8084  OR.L     D4,D0
0000084A: 7A1F  MOVEQ.L  #$1F,D5
0000084C: E38C  LSL.L    #$01,D4
0000084E: 6402  BCC.S    $00000852
00000850: 1483  MOVE.B   D3,(A2)
00000852: 524A  ADDQ.W   #$0001,A2
00000854: 51CD  DBF      D5,$0000084C
00000858: 51CA  DBF      D2,$00000836
0000085C: 72FF  MOVEQ.L  #$FF,D1
0000085E: B181  EOR.L    D0,D1
00000860: 6710  BEQ.S    $00000872
00000862: 244B  MOVEA.L  A3,A2
00000864: 7A1F  MOVEQ.L  #$1F,D5
00000866: D080  ADD.L    D0,D0
00000868: 6502  BCS.S    $0000086C
0000086A: 1498  MOVE.B   (A0)+,(A2)
0000086C: 524A  ADDQ.W   #$0001,A2
0000086E: 51CD  DBF      D5,$00000866
00000872: 244B  MOVEA.L  A3,A2
00000874: 2A9A  MOVE.L   (A2)+,(A5)
00000876: 2A9A  MOVE.L   (A2)+,(A5)
00000878: 2A9A  MOVE.L   (A2)+,(A5)
0000087A: 2A9A  MOVE.L   (A2)+,(A5)
0000087C: 2A9A  MOVE.L   (A2)+,(A5)
0000087E: 2A9A  MOVE.L   (A2)+,(A5)
00000880: 2A9A  MOVE.L   (A2)+,(A5)
00000882: 2A9A  MOVE.L   (A2)+,(A5)
00000884: 60A4  BRA.S    $0000082A
00000886: 4E75  RTS
```

## Games

### Compatible games

Known compatible titles: 6-Pak, Air Diver, Alex Kidd in the Enchanted Castle, Altered Beast, Arcade Legends Sega Mega Drive, Arnold Palmer Tournament Golf, Captain America and the Avengers, Columns, Curse, Cuty Suzuki no Ringside Angel, Decap Attack, Fastest 1, Golden Axe, Insector X, James Buster Douglas Knock Out Boxing, Last Battle, Magical Hat no Buttobi Turbo! Daibouken, Mega Games 2, Mega Games 6, Mega Games 6 Vol. 2, Midnight Resistance, New Zealand Story, The, Pat Riley Basketball, Rainbow Islands - The Story of Bubble Bobble 2, Rastan Saga II, Shove It! - The Warehouse Game, Super Mario Bros. (Unl), Trouble Shooter, Two Crude Dudes, Ultraman, Uzu Keobukseon, Verytex, Whip Rush 2222 AD, World Cup Soccer ~ World Championship Soccer, Zoom!

### Signature matches

26 hit(s) across 17 ROM file(s) of 972 scanned:

- `Alex Kidd in the Enchanted Castle (U) [!].gen` at `0x1A8A`
- `Altered Beast (UE) (REV02) [!].gen` at `0x46FE`
- `Classic Collection (UE) [!].gen` at `0x10474E`
- `Classic Collection (UE) [!].gen` at `0x1A1ACA`
- `Columns (W) (REV00) [!].gen` at `0x499A`
- `Genesis 6-Pak (U) [!].gen` at `0x84612`
- `Genesis 6-Pak (U) [!].gen` at `0x102CC6`
- `Golden Axe (W) (REV01) [!].gen` at `0x2E08`
- `Hokuto no Ken - Shin Seikimatsu Kyuuseishu Densetsu (Japan).md` at `0xA436`
- `Last Battle (UE) [!].gen` at `0xA4A0`
- `Mega Games 10 (Brazil).bin` at `0x84612`
- `Mega Games 10 (Brazil).bin` at `0xC04C2`
- `Mega Games 10 (Brazil).bin` at `0x102CC6`
- `Mega Games 2 (E) [!].gen` at `0x102DC6`
- `Mega Games 6 (Vol 1) (E) [!].gen` at `0x84612`
- `Mega Games 6 (Vol 1) (E) [!].gen` at `0xC04C2`
- `Mega Games 6 (Vol 1) (E) [!].gen` at `0x102CC6`
- `Mega Games 6 (Vol 2) (E) [!].gen` at `0x84612`
- `Mega Games 6 (Vol 2) (E) [!].gen` at `0xC04C2`
- `Mega Games 6 (Vol 3) (E) [!].gen` at `0x84612`
- `Mega Games 6 (Vol 3) (E) [!].gen` at `0xC04C2`
- `Mega Games I (E) [!].gen` at `0x84708`
- `Mega Games I (E) [!].gen` at `0xC04C2`
- `Osomatsu-kun - Hachamecha Gekijou (J) [c][!].gen` at `0x517E`
- `Sega Top 5 (B) [!].gen` at `0xC04C2`
- `World Championship Soccer (JU) (REV03) [!].gen` at `0x5F8`

`A3` build signature: 35 hit(s) across 23 ROM file(s) of 972 scanned:

- `Air Diver (U) [!].gen` at `0x63E`
- `Arnold Palmer Tournament Golf (UE) [!].gen` at `0xADEC`
- `Captain America and the Avengers (U) [!].gen` at `0x82A`
- `Captain America and the Avengers (U) [!].gen` at `0x88E`
- `Curse (J) [!].gen` at `0x5406`
- `Curse (J) [!].gen` at `0x546E`
- `Cuty Suzuki no Ringside Angel (J) [!].gen` at `0x11A2A`
- `Decap Attack (UE) [!].gen` at `0x29FB0`
- `Decap Attack (UE) [!].gen` at `0x2A012`
- `Fastest 1 (J) [!].gen` at `0xAACC`
- `Insector X (U) [!].gen` at `0x39B0`
- `Insector X (U) [!].gen` at `0x3A14`
- `James Buster Douglas Knock Out Boxing (UE) [c][!].gen` at `0x728`
- `Magical Hat no Buttobi Turbo! Daibouken (J) [!].gen` at `0x6F66`
- `Magical Hat no Buttobi Turbo! Daibouken (J) [!].gen` at `0x6FC8`
- `Midnight Resistance (U) [!].gen` at `0x88C`
- `Midnight Resistance (U) [!].gen` at `0x8F0`
- `New Zealand Story, The (J) [!].gen` at `0x822`
- `New Zealand Story, The (J) [!].gen` at `0x884`
- `Pat Riley Basketball (U) [!].gen` at `0x53B0E`
- `Rainbow Islands - The Story of Bubble Bobble 2 (J) [c][!].gen` at `0x9E8`
- `Rastan Saga II (U) [!].gen` at `0x788`
- `Rastan Saga II (U) [!].gen` at `0x7EC`
- `Shove It! - The Warehouse Game (U) [!].gen` at `0x5C4`
- `Trouble Shooter (U) [!].gen` at `0x5BF2`
- `Two Crude Dudes (U) [!].gen` at `0x8C0`
- `Two Crude Dudes (U) [!].gen` at `0x924`
- `Ultraman (J) [!].gen` at `0x992`
- `Uzu Keobukseon (K) [!].gen` at `0x1ED0`
- `Verytex (J) [c][!].gen` at `0x858`
- `Verytex (J) [c][!].gen` at `0x8BC`
- `Whip Rush 2222 AD (U) [!].gen` at `0x2801A`
- `Whip Rush 2222 AD (U) [!].gen` at `0x2807C`
- `Zoom! (JU) [!].gen` at `0x31B0`
- `Zoom! (JU) [!].gen` at `0x3214`
