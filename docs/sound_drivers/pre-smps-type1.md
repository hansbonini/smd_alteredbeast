---
title: Pre-SMPS Type 1 (Altered Beast) — Z80 sound driver
aliases: [altered-beast, altered beast, sound driver, z80, pre-smps type 1]
tags: [sega, mega-drive, sound, z80, ym2612, psg]
developer: Sega
game: Altered Beast
---

# Altered Beast sound driver

This document describes the sound driver used by *Altered Beast* (Mega Drive/Genesis), as recovered from the `smd_alteredbeast` disassembly. The 68000 loads a resident Z80 driver from the symbol `z80snd_driver` (`z80/sounddriver.bin`) and copies it into Z80 RAM.

## Hardware and roles

- **YM2612**: six FM channels.
- **SN76489 PSG**: four channels.
- **Z80**: runs the resident sound driver (binary blob).
- **68000**: initialization, Z80 bus control, command dispatch.

## Z80 initialization (68000)

Excerpt from `Altered Beast.asm` (includes `includes/helpers/init_z80.asm`):

```asm
transfer_sounddriver_to_z80:
    clr.l   (dword_FFFE1A).w
    clr.w   (word_FFFE26).w
    lea     (z80snd_driver).l,a5
    lea     (Z80_RAM).l,a6
    move.w  #$1CB,d0
loc_4946:
    move.b  (a5)+,(a6)+
    ...
    dbf     d0,loc_4946
    lea     (byte_A01D03).l,a6
    lea     (dword_FFFE20).w,a5
    move.b  (a5),(a6)+
    move.b  (a5),(a6)+
```

The loop copies `$1CC` blocks of 16 bytes (7360 bytes total) into Z80 RAM.

## PCM playback (68000)

Excerpt from `includes/helpers/play_sound.asm`:

```asm
play_sound:
    tst.w   (dword_FFFE1A).w
    beq.s   locret_49DA
    bmi.s   load_pcm
    move.b  (dword_FFFE20).w,d0
    andi.w  #$7F,d0
    cmpi.w  #$F,d0
    bhi.s   loc_49B6
    move.b  bgm_list(pc,d0.w),(dword_FFFE20).w
loc_49B6:
    move.w  #$100,(IO_Z80BUS).l
loc_49BE:
    btst    #0,(IO_Z80BUS).l
    bne.s   loc_49BE
    tst.b   (byte_A0017F).l
    beq.w   transfer_sounddriver_to_z80
    move.w  #0,(IO_Z80BUS).l
locret_49DA:
    rts
```

## 68000 to Z80 communication

Helpers verified in `includes/helpers/`:

- `write_z80ram_1d03`: writes `d7` to `$A01D03` (when the driver is inactive) and updates `dword_FFFE20`.
- `write_z80ram_1d05`: writes `d7` to `$A01D05`.
- `write_z80ram_1d06`: writes `d7` to `$A01D06`.

Excerpt from `includes/helpers/write_z80ram_1d03.asm`:

```asm
write_z80ram_1d03:
    tst.w   (dword_FFFE1A).w
    bne.s   loc_4AEC
    move.w  #$100,(IO_Z80BUS).l
loc_4AD4:
    btst    #0,(IO_Z80BUS).l
    bne.s   loc_4AD4
    move.b  d7,(byte_A01D03).l
    move.w  #0,(IO_Z80BUS).l
loc_4AEC:
    move.b  d7,(dword_FFFE20).w
    rts
```

Observed command values on the 68000 side:

- `$8001`–`$8006`: select entries from `pcm_list` (PCM) via `dword_FFFE1A`.
- `$80`–`$8F`: BGM indices remapped by `bgm_list`.

## Sound data

Everything below is read from the Z80 code. Pointers are little-endian Z80 addresses.

**Where it is.** Songs are in ROM: the driver selects the 32 KB bank at `$10000` with constants, so they appear at Z80 `$8000`. Sound effects are inside the driver itself.

| Z80 address | Content |
|---|---|
| `$8000` | pointer to the song table (`$8035`: 14 songs, ids `$81`-`$8E`) |
| `$8002` | pointer to the envelope table |
| `$8006` | pointer to the instrument table (register and value pairs up to `$83`) |
| `$14D7` | effect table, ids `$90`-`$C2` |
| `$14CF` | special effect table, ids `$D0`-`$D3` |
| `$14C0` | tempo of each song: every that many frames all tracks wait one frame (0 = never) |

The 68000 maps its own ids `$80`-`$8F` to songs with a 16-byte table (ROM `$49DC`), and `$E0`-`$E3` are commands: fade out, the drum sample in the driver, stop, silence the PSG.

**Header.** One byte with the number of tracks, then nine bytes a track:

| Byte | Meaning |
|---|---|
| 0 | flags: bit 7 playing, bit 5 pitch slides, bit 3 raw frequencies |
| 1 | channel: 0-2 FM1-FM3, 4-6 FM4-FM6; bit 3 makes the third track of a song melodic instead of drums |
| 2 | tick multiplier |
| 3-4 | track address |
| 5 | transpose |
| 6 | envelope |
| 7 | instrument |
| 8 | volume (added to the operators' total level) |

**Track.** `$01`-`$7F` is a duration and plays the last note again; `$80` is a rest and `$81`-`$DF` a note (C of octave 1 upwards), each with an optional duration after it, the last one being kept otherwise. With slides on, two bytes of slide come between the note and its duration, which is then required. With raw frequencies on, a note is two bytes of frequency. On the drum track the note byte selects the drums.

| Command | Bytes after it | Meaning |
|---|---|---|
| `$E5` | 0 | pause the music |
| `$E6` | 1 | add to the volume |
| `$E7` | 3 | drum volumes (stored, never used) |
| `$E8` | 4 | FM3 melodic, with the detune of its four operators |
| `$E9`, `$EA`, `$EB` | 1 | LFO speed, FMS, AMS |
| `$EE` | 1 | 1: notes are held into each other; 0: normal |
| `$EF` | 1 | instrument |
| `$F0` | 1 | volume |
| `$F1` | 0 | FM3 back to drums |
| `$F2` | 0 | end of the track |
| `$F3` | 1 | PSG noise |
| `$F4` | 1 | envelope |
| `$F6` | 2 | jump |
| `$F7` | 4 | loop: counter number, times, address |
| `$F8`, `$F9` | 2, 0 | call, return |
| `$FA` | 1 | tick multiplier |
| `$FB` | 1 | add to the transpose |
| `$FC` | 1 | pitch slides on (1) or off |
| `$FD` | 1 | raw frequencies on (1) or off |
| `$FE` | 4 | detune of FM3's four operators |
| `$FF` | 1 | pan |

`$E0`-`$E4` act as `$F3`; `$EC` and `$ED` skip one byte; `$F5` skips two and sets the instrument number.

## Limitations

- The addresses and tables above are those of *Altered Beast*; the other known games were not checked against them.

## Known games

- Alex Kidd in the Enchanted Castle
- Altered Beast
- Flash Point (Unreleased)
- Space Harrier II
- Super Thunder Blade

## Assembly routine

Driver size: 0x1CC0 bytes. ROM offset: 0x0001919E. Z80 entry point is at driver offset 0x0069.

`asm
00000000: F3           di
00000001: ED 56        im    1
00000003: C3 69 00     jp    69h
00000006: 00           nop
00000007: 00           nop
00000008: 00           nop
00000009: 00           nop
0000000A: 00           nop
0000000B: 00           nop
0000000C: 00           nop
0000000D: 00           nop
0000000E: 00           nop
0000000F: 00           nop
00000010: 00           nop
00000011: 00           nop
00000012: 00           nop
00000013: 00           nop
00000014: 00           nop
00000015: 00           nop
00000016: 00           nop
00000017: 00           nop
00000018: 00           nop
00000019: 00           nop
0000001A: 00           nop
0000001B: 00           nop
0000001C: 00           nop
0000001D: 00           nop
0000001E: 00           nop
0000001F: 00           nop
00000020: 00           nop
00000021: 00           nop
00000022: 00           nop
00000023: 00           nop
00000024: 00           nop
00000025: 00           nop
00000026: 00           nop
00000027: 00           nop
00000028: 00           nop
00000029: 00           nop
0000002A: 00           nop
0000002B: 00           nop
0000002C: 00           nop
0000002D: 00           nop
0000002E: 00           nop
0000002F: 00           nop
00000030: 00           nop
00000031: 00           nop
00000032: 00           nop
00000033: 00           nop
00000034: 00           nop
00000035: 00           nop
00000036: 00           nop
00000037: 00           nop
00000038: F3           di
00000039: DB BF        in    0BFh
0000003B: F5           push  af
0000003C: 08           ex    af,af'
0000003D: F5           push  af
0000003E: C5           push  bc
0000003F: D5           push  de
00000040: E5           push  hl
00000041: FD E5        push  iy
00000043: DD E5        push  ix
00000045: CD 57 00     call  57h
00000048: CD 64 02     call  264h
0000004B: DD E1        pop   ix
0000004D: FD E1        pop   iy
0000004F: E1           pop   hl
00000050: D1           pop   de
00000051: C1           pop   bc
00000052: F1           pop   af
00000053: 08           ex    af,af'
00000054: F1           pop   af
00000055: FB           ei
00000056: C9           ret
00000057: 01 E0 01     ld    bc,1E0h
0000005A: E5           push  hl
0000005B: E1           pop   hl
0000005C: 0B           dec   bc
0000005D: 79           ld    a,c
0000005E: B7           or    a
0000005F: 20 F9        jr    nz,5Ah
00000061: C9           ret
00000062: 00           nop
00000063: 00           nop
00000064: 00           nop
00000065: 00           nop
00000066: C3 00 00     jp    0
00000069: 31 FF 1F     ld    sp,1FFFh
0000006C: AF           xor   a
0000006D: 21 05 1D     ld    hl,1D05h
00000070: 11 06 1D     ld    de,1D06h
00000073: 01 F9 02     ld    bc,2F9h
00000076: 77           ld    (hl),a
00000077: ED B0        ldir
00000079: AF           xor   a
0000007A: 32 00 60     ld    (6000h),a
0000007D: 3E 01        ld    a,1
0000007F: 32 00 60     ld    (6000h),a
00000082: AF           xor   a
00000083: 32 00 60     ld    (6000h),a
00000086: 32 00 60     ld    (6000h),a
00000089: 32 00 60     ld    (6000h),a
0000008C: 32 00 60     ld    (6000h),a
0000008F: 32 00 60     ld    (6000h),a
00000092: 32 00 60     ld    (6000h),a
00000095: 32 00 60     ld    (6000h),a
00000098: CD F4 0C     call  0CF4h
0000009B: 3E 2F        ld    a,2Fh
0000009D: 32 00 40     ld    (4000h),a
000000A0: 32 02 40     ld    (4002h),a
000000A3: CD B7 00     call  0B7h
000000A6: 3E 2D        ld    a,2Dh
000000A8: 32 00 40     ld    (4000h),a
000000AB: 32 02 40     ld    (4002h),a
000000AE: FB           ei
000000AF: 00           nop
000000B0: C3 AF 00     jp    0AFh
000000B3: 32 03 1D     ld    (1D03h),a
000000B6: C9           ret
000000B7: DD 21 65 00  ld    ix,65h
000000BB: CD D2 0C     call  0CD2h
000000BE: 3E 40        ld    a,40h
000000C0: 32 10 1D     ld    (1D10h),a
000000C3: 0E 27        ld    c,27h
000000C5: CD DD 0D     call  0DDDh
000000C8: C9           ret
000000C9: 3A 08 1D     ld    a,(1D08h)
000000CC: B7           or    a
000000CD: C8           ret   z
000000CE: CD 05 0D     call  0D05h
000000D1: E1           pop   hl
000000D2: C9           ret
000000D3: 3A 08 1D     ld    a,(1D08h)
000000D6: B7           or    a
000000D7: C8           ret   z
000000D8: 3A 09 1D     ld    a,(1D09h)
000000DB: B7           or    a
000000DC: C8           ret   z
000000DD: AF           xor   a
000000DE: 32 08 1D     ld    (1D08h),a
000000E1: 32 09 1D     ld    (1D09h),a
000000E4: CD 2D 0D     call  0D2Dh
000000E7: C9           ret
000000E8: 3A 0C 1D     ld    a,(1D0Ch)
000000EB: B7           or    a
000000EC: C8           ret   z
000000ED: 3A 0D 1D     ld    a,(1D0Dh)
000000F0: 3D           dec   a
000000F1: 28 04        jr    z,0F7h
000000F3: 32 0D 1D     ld    (1D0Dh),a
000000F6: C9           ret
000000F7: 3E 02        ld    a,2
000000F9: 32 0D 1D     ld    (1D0Dh),a
000000FC: 3A 0C 1D     ld    a,(1D0Ch)
000000FF: 3D           dec   a
00000100: 32 0C 1D     ld    (1D0Ch),a
00000103: CA C1 0C     jp    z,0CC1h
00000106: 21 4E 1D     ld    hl,1D4Eh
00000109: 11 30 00     ld    de,30h
0000010C: 06 06        ld    b,6
0000010E: 7E           ld    a,(hl)
0000010F: 3C           inc   a
00000110: FE 7F        cp    7Fh
00000112: 30 01        jr    nc,115h
00000114: 77           ld    (hl),a
00000115: 19           add   hl,de
00000116: 10 F6        djnz  0F6h
00000118: FD 21 46 1D  ld    iy,1D46h
0000011C: 11 30 00     ld    de,30h
0000011F: 06 06        ld    b,6
00000121: FD 7E 01     ld    a,(iy+1)
00000124: FE 02        cp    2
00000126: CA 3E 01     jp    z,13Eh
00000129: FD 7E 17     ld    a,(iy+23)
0000012C: E6 07        and   7
0000012E: FE 04        cp    4
00000130: CA 69 01     jp    z,169h
00000133: DA 7D 01     jp    c,17Dh
00000136: FE 07        cp    7
00000138: DA 55 01     jp    c,155h
0000013B: C3 43 01     jp    143h
0000013E: FD 19        add   iy,de
00000140: 10 DF        djnz  0DFh
00000142: C9           ret
00000143: CD 9E 01     call  19Eh
00000146: 4F           ld    c,a
00000147: FD 7E 08     ld    a,(iy+8)
0000014A: FD 86 18     add   a,(iy+24)
0000014D: FE 7F        cp    7Fh
0000014F: D2 94 01     jp    nc,194h
00000152: CD A6 01     call  1A6h
00000155: CD 9E 01     call  19Eh
00000158: C6 04        add   a,4
0000015A: 4F           ld    c,a
0000015B: FD 7E 08     ld    a,(iy+8)
0000015E: FD 86 1A     add   a,(iy+26)
00000161: FE 7F        cp    7Fh
00000163: D2 94 01     jp    nc,194h
00000166: CD A6 01     call  1A6h
00000169: CD 9E 01     call  19Eh
0000016C: C6 08        add   a,8
0000016E: 4F           ld    c,a
0000016F: FD 7E 08     ld    a,(iy+8)
00000172: FD 86 19     add   a,(iy+25)
00000175: FE 7F        cp    7Fh
00000177: D2 94 01     jp    nc,194h
0000017A: CD A6 01     call  1A6h
0000017D: CD 9E 01     call  19Eh
00000180: C6 0C        add   a,0Ch
00000182: 4F           ld    c,a
00000183: FD 7E 08     ld    a,(iy+8)
00000186: FD 86 1B     add   a,(iy+27)
00000189: FE 7F        cp    7Fh
0000018B: D2 94 01     jp    nc,194h
0000018E: CD A6 01     call  1A6h
00000191: C3 3E 01     jp    13Eh
00000194: AF           xor   a
00000195: 32 0C 1D     ld    (1D0Ch),a
00000198: 32 0D 1D     ld    (1D0Dh),a
0000019B: C3 C1 0C     jp    0CC1h
0000019E: FD 7E 01     ld    a,(iy+1)
000001A1: E6 03        and   3
000001A3: C6 40        add   a,40h
000001A5: C9           ret
000001A6: FD CB 01 56  bit   2,(iy+1)
000001AA: 20 04        jr    nz,1B0h
000001AC: CD D8 0D     call  0DD8h
000001AF: C9           ret
000001B0: CD EF 0D     call  0DEFh
000001B3: C9           ret
000001B4: 3E E0        ld    a,0E0h
000001B6: 32 0C 1D     ld    (1D0Ch),a
000001B9: 3E 02        ld    a,2
000001BB: 32 0D 1D     ld    (1D0Dh),a
000001BE: AF           xor   a
000001BF: 32 A6 1D     ld    (1DA6h),a
000001C2: 32 36 1E     ld    (1E36h),a
000001C5: 32 66 1E     ld    (1E66h),a
000001C8: 32 96 1E     ld    (1E96h),a
000001CB: 32 C6 1E     ld    (1EC6h),a
000001CE: 32 F6 1E     ld    (1EF6h),a
000001D1: 32 26 1F     ld    (1F26h),a
000001D4: CD F4 0C     call  0CF4h
000001D7: C3 5D 11     jp    115Dh
000001DA: 21 01 1D     ld    hl,1D01h
000001DD: 7E           ld    a,(hl)
000001DE: B7           or    a
000001DF: C8           ret   z
000001E0: 35           dec   (hl)
000001E1: C0           ret   nz
000001E2: 3A 02 1D     ld    a,(1D02h)
000001E5: 77           ld    (hl),a
000001E6: 21 50 1D     ld    hl,1D50h
000001E9: 11 30 00     ld    de,30h
000001EC: 06 06        ld    b,6
000001EE: 34           inc   (hl)
000001EF: 19           add   hl,de
000001F0: 10 FC        djnz  0FCh
000001F2: C9           ret
000001F3: CB D6        set   2,(hl)
000001F5: C9           ret
000001F6: 21 66 1E     ld    hl,1E66h
000001F9: CB 7E        bit   7,(hl)
000001FB: C8           ret   z
000001FC: 3A F6 1E     ld    a,(1EF6h)
000001FF: B7           or    a
00000200: FA 09 02     jp    m,209h
00000203: 21 06 1E     ld    hl,1E06h
00000206: CB D6        set   2,(hl)
00000208: C9           ret
00000209: CB D6        set   2,(hl)
0000020B: C9           ret
0000020C: 21 96 1E     ld    hl,1E96h
0000020F: CB 7E        bit   7,(hl)
00000211: C8           ret   z
00000212: 3A 26 1F     ld    a,(1F26h)
00000215: B7           or    a
00000216: FA 1F 02     jp    m,21Fh
00000219: 21 36 1E     ld    hl,1E36h
0000021C: CB D6        set   2,(hl)
0000021E: C9           ret
0000021F: CB D6        set   2,(hl)
00000221: C9           ret
00000222: 11 04 1D     ld    de,1D04h
00000225: CD 31 02     call  231h
00000228: 11 05 1D     ld    de,1D05h
0000022B: CD 31 02     call  231h
0000022E: 11 06 1D     ld    de,1D06h
00000231: 1A           ld    a,(de)
00000232: CB 7F        bit   7,a
00000234: C8           ret   z
00000235: E6 7F        and   7Fh
00000237: 21 5C 14     ld    hl,145Ch
0000023A: 3D           dec   a
0000023B: 06 00        ld    b,0
0000023D: 4F           ld    c,a
0000023E: 09           add   hl,bc
0000023F: CB 7E        bit   7,(hl)
00000241: 28 0E        jr    z,251h
00000243: 1A           ld    a,(de)
00000244: 32 03 1D     ld    (1D03h),a
00000247: AF           xor   a
00000248: 21 04 1D     ld    hl,1D04h
0000024B: 77           ld    (hl),a
0000024C: 23           inc   hl
0000024D: 77           ld    (hl),a
0000024E: 23           inc   hl
0000024F: 77           ld    (hl),a
00000250: C9           ret
00000251: 3A 0A 1D     ld    a,(1D0Ah)
00000254: BE           cp    (hl)
00000255: 28 02        jr    z,259h
00000257: 30 08        jr    nc,261h
00000259: 1A           ld    a,(de)
0000025A: 32 03 1D     ld    (1D03h),a
0000025D: 7E           ld    a,(hl)
0000025E: 32 0A 1D     ld    (1D0Ah),a
00000261: AF           xor   a
00000262: 12           ld    (de),a
00000263: C9           ret
00000264: CD D3 00     call  0D3h
00000267: CD C9 00     call  0C9h
0000026A: CD DA 01     call  1DAh
0000026D: CD 22 02     call  222h
00000270: CD E8 00     call  0E8h
00000273: CD 31 10     call  1031h
00000276: CD F6 01     call  1F6h
00000279: CD 0C 02     call  20Ch
0000027C: DD 21 46 1D  ld    ix,1D46h
00000280: 06 0C        ld    b,0Ch
00000282: C5           push  bc
00000283: 3E 0A        ld    a,0Ah
00000285: B8           cp    b
00000286: 28 10        jr    z,298h
00000288: DD CB 00 7E  bit   7,(ix+0)
0000028C: C4 8B 05     call  nz,58Bh
0000028F: 11 30 00     ld    de,30h
00000292: DD 19        add   ix,de
00000294: C1           pop   bc
00000295: 10 EB        djnz  0EBh
00000297: C9           ret
00000298: DD CB 00 7E  bit   7,(ix+0)
0000029C: C4 A1 02     call  nz,2A1h
0000029F: 18 EE        jr    28Fh
000002A1: DD CB 01 5E  bit   3,(ix+1)
000002A5: C2 8B 05     jp    nz,58Bh
000002A8: DD 34 0B     inc   (ix+11)
000002AB: DD 7E 0A     ld    a,(ix+10)
000002AE: DD 96 0B     sub   (ix+11)
000002B1: CA B8 02     jp    z,2B8h
000002B4: CD 81 04     call  481h
000002B7: C9           ret
000002B8: DD CB 00 56  bit   2,(ix+0)
000002BC: CC 3B 07     call  z,73Bh
000002BF: DD 5E 03     ld    e,(ix+3)
000002C2: DD 56 04     ld    d,(ix+4)
000002C5: 1A           ld    a,(de)
000002C6: 08           ex    af,af'
000002C7: 1A           ld    a,(de)
000002C8: 08           ex    af,af'
000002C9: 13           inc   de
000002CA: FE E0        cp    0E0h
000002CC: D2 77 04     jp    nc,477h
000002CF: DD CB 01 5E  bit   3,(ix+1)
000002D3: CA DC 02     jp    z,2DCh
000002D6: CD 9C 07     call  79Ch
000002D9: C3 97 05     jp    597h
000002DC: FE 7F        cp    7Fh
000002DE: D2 EF 02     jp    nc,2EFh
000002E1: DD 7E 10     ld    a,(ix+16)
000002E4: DD CB 00 56  bit   2,(ix+0)
000002E8: CA EF 02     jp    z,2EFh
000002EB: 08           ex    af,af'
000002EC: C3 E1 07     jp    7E1h
000002EF: DD CB 00 56  bit   2,(ix+0)
000002F3: C2 D3 07     jp    nz,7D3h
000002F6: FE 80        cp    80h
000002F8: C2 09 03     jp    nz,309h
000002FB: F5           push  af
000002FC: E5           push  hl
000002FD: C5           push  bc
000002FE: 21 20 10     ld    hl,1020h
00000301: 06 02        ld    b,2
00000303: CD 6A 0E     call  0E6Ah
00000306: C1           pop   bc
00000307: E1           pop   hl
00000308: F1           pop   af
00000309: CB 5F        bit   3,a
0000030B: DD 77 10     ld    (ix+16),a
0000030E: C2 2B 03     jp    nz,32Bh
00000311: DD 7E 10     ld    a,(ix+16)
00000314: CB 47        bit   0,a
00000316: C4 53 03     call  nz,353h
00000319: DD 7E 10     ld    a,(ix+16)
0000031C: CB 57        bit   2,a
0000031E: C4 87 03     call  nz,387h
00000321: 08           ex    af,af'
00000322: FE 80        cp    80h
00000324: DA E1 07     jp    c,7E1h
00000327: 08           ex    af,af'
00000328: C3 D3 07     jp    7D3h
0000032B: C5           push  bc
0000032C: D5           push  de
0000032D: E5           push  hl
0000032E: 21 F7 03     ld    hl,3F7h
00000331: CB 6F        bit   5,a
00000333: 28 03        jr    z,338h
00000335: 21 F7 03     ld    hl,3F7h
00000338: 11 26 1D     ld    de,1D26h
0000033B: 01 0A 00     ld    bc,0Ah
0000033E: ED B0        ldir
00000340: 06 02        ld    b,2
00000342: 3A 28 1D     ld    a,(1D28h)
00000345: 67           ld    h,a
00000346: 3A 27 1D     ld    a,(1D27h)
00000349: 6F           ld    l,a
0000034A: CD FC 0D     call  0DFCh
0000034D: E1           pop   hl
0000034E: D1           pop   de
0000034F: C1           pop   bc
00000350: C3 19 03     jp    319h
00000353: C5           push  bc
00000354: D5           push  de
00000355: E5           push  hl
00000356: 21 01 04     ld    hl,401h
00000359: CB 6F        bit   5,a
0000035B: 28 03        jr    z,360h
0000035D: 21 01 04     ld    hl,401h
00000360: 11 26 1D     ld    de,1D26h
00000363: 01 0A 00     ld    bc,0Ah
00000366: ED B0        ldir
00000368: 06 02        ld    b,2
0000036A: 3A 28 1D     ld    a,(1D28h)
0000036D: 67           ld    h,a
0000036E: 3A 27 1D     ld    a,(1D27h)
00000371: 6F           ld    l,a
00000372: CD FC 0D     call  0DFCh
00000375: 3A 24 1D     ld    a,(1D24h)
00000378: DD 7E 08     ld    a,(ix+8)
0000037B: DD 86 19     add   a,(ix+25)
0000037E: 0E 4A        ld    c,4Ah
00000380: CD D8 0D     call  0DD8h
00000383: E1           pop   hl
00000384: D1           pop   de
00000385: C1           pop   bc
00000386: C9           ret
00000387: C5           push  bc
00000388: D5           push  de
00000389: E5           push  hl
0000038A: 21 E3 03     ld    hl,3E3h
0000038D: CB 67        bit   4,a
0000038F: 28 03        jr    z,394h
00000391: 21 ED 03     ld    hl,3EDh
00000394: 11 36 1D     ld    de,1D36h
00000397: 01 0A 00     ld    bc,0Ah
0000039A: ED B0        ldir
0000039C: 06 02        ld    b,2
0000039E: 3A 38 1D     ld    a,(1D38h)
000003A1: 67           ld    h,a
000003A2: 3A 37 1D     ld    a,(1D37h)
000003A5: 6F           ld    l,a
000003A6: CD FC 0D     call  0DFCh
000003A9: DD CB 10 66  bit   4,(ix+16)
000003AD: 20 0F        jr    nz,3BEh
000003AF: DD 7E 08     ld    a,(ix+8)
000003B2: DD 86 1B     add   a,(ix+27)
000003B5: 0E 4E        ld    c,4Eh
000003B7: CD D8 0D     call  0DD8h
000003BA: E1           pop   hl
000003BB: D1           pop   de
000003BC: C1           pop   bc
000003BD: C9           ret
000003BE: DD 7E 19     ld    a,(ix+25)
000003C1: DD 86 08     add   a,(ix+8)
000003C4: 0E 4A        ld    c,4Ah
000003C6: CD D8 0D     call  0DD8h
000003C9: DD 7E 1A     ld    a,(ix+26)
000003CC: DD 86 08     add   a,(ix+8)
000003CF: 0E 46        ld    c,46h
000003D1: CD D8 0D     call  0DD8h
000003D4: DD 7E 1B     ld    a,(ix+27)
000003D7: DD 86 08     add   a,(ix+8)
000003DA: 0E 4E        ld    c,4Eh
000003DC: CD D8 0D     call  0DD8h
000003DF: E1           pop   hl
000003E0: D1           pop   de
000003E1: C1           pop   bc
000003E2: C9           ret
000003E3: C0           ret   nz
000003E4: 43           ld    b,e
000003E5: 04           inc   b
000003E6: 11 3A 10     ld    de,103Ah
000003E9: 2A 00 00     ld    hl,(0)
000003EC: 06 C0        ld    b,0C0h
000003EE: 5E           ld    e,(hl)
000003EF: 04           inc   b
000003F0: 15           dec   d
000003F1: 32 15 87     ld    (8715h),a
000003F4: 10 01        djnz  1
000003F6: 06 C0        ld    b,0C0h
000003F8: 0B           dec   bc
000003F9: 04           inc   b
000003FA: 15           dec   d
000003FB: 4C           ld    c,h
000003FC: 15           dec   d
000003FD: 87           add   a,a
000003FE: F8           ret   m
000003FF: F0           ret   p
00000400: 06 C0        ld    b,0C0h
00000402: 28 04        jr    z,408h
00000404: 33           inc   sp
00000405: E4 32 00     call  po,32h
00000408: 00           nop
00000409: 00           nop
0000040A: 04           inc   b
0000040B: 30 73        jr    nc,480h
0000040D: 38 30        jr    c,43Fh
0000040F: 40           ld    b,b
00000410: 0E 48        ld    c,48h
00000412: 00           nop
00000413: 50           ld    d,b
00000414: 16 58        ld    d,58h
00000416: 1F           rra
00000417: 60           ld    h,b
00000418: 1F           rra
00000419: 68           ld    l,b
0000041A: 9F           sbc   a,a
0000041B: 70           ld    (hl),b
0000041C: 00           nop
0000041D: 78           ld    a,b
0000041E: 13           inc   de
0000041F: 80           add   a,b
00000420: 03           inc   bc
00000421: 88           adc   a,b
00000422: 04           inc   b
00000423: B0           or    b
00000424: 3D           dec   a
00000425: B4           or    h
00000426: C0           ret   nz
00000427: 83           add   a,e
00000428: B0           or    b
00000429: 34           inc   (hl)
0000042A: 30 19        jr    nc,445h
0000042C: 38 0F        jr    c,43Dh
0000042E: 40           ld    b,b
0000042F: 02           ld    (bc),a
00000430: 48           ld    c,b
00000431: 08           ex    af,af'
00000432: 50           ld    d,b
00000433: 18 58        jr    48Dh
00000435: 18 60        jr    497h
00000437: 10 68        djnz  68h
00000439: 13           inc   de
0000043A: 70           ld    (hl),b
0000043B: 15           dec   d
0000043C: 78           ld    a,b
0000043D: 20 80        jr    nz,3BFh
0000043F: 5F           ld    e,a
00000440: 88           adc   a,b
00000441: 8F           adc   a,a
00000442: 83           add   a,e
00000443: B0           or    b
00000444: 34           inc   (hl)
00000445: 34           inc   (hl)
00000446: 71           ld    (hl),c
00000447: 3C           inc   a
00000448: 18 44        jr    48Eh
0000044A: 09           add   hl,bc
0000044B: 4C           ld    c,h
0000044C: 00           nop
0000044D: 54           ld    d,h
0000044E: 1F           rra
0000044F: 5C           ld    e,h
00000450: 1F           rra
00000451: 64           ld    h,h
00000452: 13           inc   de
00000453: 6C           ld    l,h
00000454: 13           inc   de
00000455: 74           ld    (hl),h
00000456: 15           dec   d
00000457: 7C           ld    a,h
00000458: 17           rla
00000459: 84           add   a,h
0000045A: 24           inc   h
0000045B: 8C           adc   a,h
0000045C: A6           and   (hl)
0000045D: 83           add   a,e
0000045E: 34           inc   (hl)
0000045F: 02           ld    (bc),a
00000460: 3C           inc   a
00000461: 02           ld    (bc),a
00000462: 44           ld    b,h
00000463: 01 4C 0A     ld    bc,0A4Ch
00000466: 54           ld    d,h
00000467: 1F           rra
00000468: 5C           ld    e,h
00000469: 1F           rra
0000046A: 64           ld    h,h
0000046B: 8F           adc   a,a
0000046C: 6C           ld    l,h
0000046D: 9F           sbc   a,a
0000046E: 74           ld    (hl),h
0000046F: D3 7C        out   7Ch
00000471: D0           ret   nc
00000472: 84           add   a,h
00000473: 18 8C        jr    401h
00000475: 08           ex    af,af'
00000476: 83           add   a,e
00000477: 21 7D 04     ld    hl,47Dh
0000047A: C3 33 08     jp    833h
0000047D: 13           inc   de
0000047E: C3 C5 02     jp    2C5h
00000481: DD CB 00 56  bit   2,(ix+0)
00000485: C0           ret   nz
00000486: 3A 26 1D     ld    a,(1D26h)
00000489: CB 7F        bit   7,a
0000048B: CA 9B 04     jp    z,49Bh
0000048E: 3A 2F 1D     ld    a,(1D2Fh)
00000491: 3D           dec   a
00000492: 32 2F 1D     ld    (1D2Fh),a
00000495: CA 73 05     jp    z,573h
00000498: CD 09 05     call  509h
0000049B: 3A 36 1D     ld    a,(1D36h)
0000049E: CB 7F        bit   7,a
000004A0: CA B0 04     jp    z,4B0h
000004A3: 3A 3F 1D     ld    a,(1D3Fh)
000004A6: 3D           dec   a
000004A7: 32 3F 1D     ld    (1D3Fh),a
000004AA: CA 7F 05     jp    z,57Fh
000004AD: CD 3E 05     call  53Eh
000004B0: 3A 26 1D     ld    a,(1D26h)
000004B3: CB 77        bit   6,a
000004B5: C4 C1 04     call  nz,4C1h
000004B8: 3A 36 1D     ld    a,(1D36h)
000004BB: CB 77        bit   6,a
000004BD: C4 D9 04     call  nz,4D9h
000004C0: C9           ret
000004C1: 3A 36 1D     ld    a,(1D36h)
000004C4: CB 77        bit   6,a
000004C6: C2 F1 04     jp    nz,4F1h
000004C9: 3E 32        ld    a,32h
000004CB: 0E 28        ld    c,28h
000004CD: CD D8 0D     call  0DD8h
000004D0: 3A 26 1D     ld    a,(1D26h)
000004D3: CB B7        res   6,a
000004D5: 32 26 1D     ld    (1D26h),a
000004D8: C9           ret
000004D9: 3A 26 1D     ld    a,(1D26h)
000004DC: CB 77        bit   6,a
000004DE: C2 F1 04     jp    nz,4F1h
000004E1: 3E C2        ld    a,0C2h
000004E3: 0E 28        ld    c,28h
000004E5: CD D8 0D     call  0DD8h
000004E8: 3A 36 1D     ld    a,(1D36h)
000004EB: CB B7        res   6,a
000004ED: 32 36 1D     ld    (1D36h),a
000004F0: C9           ret
000004F1: 3E F2        ld    a,0F2h
000004F3: 0E 28        ld    c,28h
000004F5: CD D8 0D     call  0DD8h
000004F8: 3A 26 1D     ld    a,(1D26h)
000004FB: CB B7        res   6,a
000004FD: 32 26 1D     ld    (1D26h),a
00000500: 3A 36 1D     ld    a,(1D36h)
00000503: CB B7        res   6,a
00000505: 32 36 1D     ld    (1D36h),a
00000508: C9           ret
00000509: 3A 29 1D     ld    a,(1D29h)
0000050C: 0E AD        ld    c,0ADh
0000050E: CD D8 0D     call  0DD8h
00000511: 3A 2A 1D     ld    a,(1D2Ah)
00000514: F5           push  af
00000515: 3A 2D 1D     ld    a,(1D2Dh)
00000518: 47           ld    b,a
00000519: F1           pop   af
0000051A: 80           add   a,b
0000051B: 32 2A 1D     ld    (1D2Ah),a
0000051E: 0E A9        ld    c,0A9h
00000520: CD D8 0D     call  0DD8h
00000523: 3A 2B 1D     ld    a,(1D2Bh)
00000526: 0E AE        ld    c,0AEh
00000528: CD D8 0D     call  0DD8h
0000052B: 3A 2C 1D     ld    a,(1D2Ch)
0000052E: F5           push  af
0000052F: 3A 2E 1D     ld    a,(1D2Eh)
00000532: 47           ld    b,a
00000533: F1           pop   af
00000534: 80           add   a,b
00000535: 32 2C 1D     ld    (1D2Ch),a
00000538: 0E AA        ld    c,0AAh
0000053A: CD D8 0D     call  0DD8h
0000053D: C9           ret
0000053E: 3A 39 1D     ld    a,(1D39h)
00000541: 0E AC        ld    c,0ACh
00000543: CD D8 0D     call  0DD8h
00000546: 3A 3A 1D     ld    a,(1D3Ah)
00000549: F5           push  af
0000054A: 3A 3D 1D     ld    a,(1D3Dh)
0000054D: 47           ld    b,a
0000054E: F1           pop   af
0000054F: 80           add   a,b
00000550: 32 3A 1D     ld    (1D3Ah),a
00000553: 0E A8        ld    c,0A8h
00000555: CD D8 0D     call  0DD8h
00000558: 3A 3B 1D     ld    a,(1D3Bh)
0000055B: 0E A6        ld    c,0A6h
0000055D: CD D8 0D     call  0DD8h
00000560: 3A 3C 1D     ld    a,(1D3Ch)
00000563: F5           push  af
00000564: 3A 3E 1D     ld    a,(1D3Eh)
00000567: 47           ld    b,a
00000568: F1           pop   af
00000569: 80           add   a,b
0000056A: 32 3C 1D     ld    (1D3Ch),a
0000056D: 0E A2        ld    c,0A2h
0000056F: CD D8 0D     call  0DD8h
00000572: C9           ret
00000573: 3A 26 1D     ld    a,(1D26h)
00000576: CB BF        res   7,a
00000578: 32 26 1D     ld    (1D26h),a
0000057B: CD 3B 07     call  73Bh
0000057E: C9           ret
0000057F: 3A 36 1D     ld    a,(1D36h)
00000582: CB BF        res   7,a
00000584: 32 36 1D     ld    (1D36h),a
00000587: CD 3B 07     call  73Bh
0000058A: C9           ret
0000058B: DD 34 0B     inc   (ix+11)
0000058E: DD 7E 0A     ld    a,(ix+10)
00000591: DD 96 0B     sub   (ix+11)
00000594: CC 8F 07     call  z,78Fh
00000597: 32 0E 1D     ld    (1D0Eh),a
0000059A: FE 80        cp    80h
0000059C: CA 26 06     jp    z,626h
0000059F: DD CB 00 6E  bit   5,(ix+0)
000005A3: CA 26 06     jp    z,626h
000005A6: DD CB 00 5E  bit   3,(ix+0)
000005AA: C2 1F 06     jp    nz,61Fh
000005AD: DD 7E 11     ld    a,(ix+17)
000005B0: CB 7F        bit   7,a
000005B2: 28 3A        jr    z,5EEh
000005B4: DD 86 0E     add   a,(ix+14)
000005B7: DA BD 05     jp    c,5BDh
000005BA: DD 35 0F     dec   (ix+15)
000005BD: DD 77 0E     ld    (ix+14),a
000005C0: DD 7E 0F     ld    a,(ix+15)
000005C3: E6 07        and   7
000005C5: FE 02        cp    2
000005C7: C2 26 06     jp    nz,626h
000005CA: DD 7E 0E     ld    a,(ix+14)
000005CD: FE 46        cp    46h
000005CF: D2 23 06     jp    nc,623h
000005D2: D6 46        sub   46h
000005D4: C6 8C        add   a,8Ch
000005D6: DD 77 0E     ld    (ix+14),a
000005D9: DD 35 0F     dec   (ix+15)
000005DC: DD 35 0F     dec   (ix+15)
000005DF: DD 35 0F     dec   (ix+15)
000005E2: DD 35 0F     dec   (ix+15)
000005E5: DD 35 0F     dec   (ix+15)
000005E8: DD 35 0F     dec   (ix+15)
000005EB: C3 1F 06     jp    61Fh
000005EE: DD 86 0E     add   a,(ix+14)
000005F1: D2 F7 05     jp    nc,5F7h
000005F4: DD 34 0F     inc   (ix+15)
000005F7: DD CB 0F 56  bit   2,(ix+15)
000005FB: CA 23 06     jp    z,623h
000005FE: FE D2        cp    0D2h
00000600: DA 23 06     jp    c,623h
00000603: D6 D2        sub   0D2h
00000605: C6 69        add   a,69h
00000607: DD 77 0E     ld    (ix+14),a
0000060A: DD 34 0F     inc   (ix+15)
0000060D: DD 34 0F     inc   (ix+15)
00000610: DD 34 0F     inc   (ix+15)
00000613: DD 34 0F     inc   (ix+15)
00000616: DD 34 0F     inc   (ix+15)
00000619: DD 34 0F     inc   (ix+15)
0000061C: C3 1F 06     jp    61Fh
0000061F: DD CB 00 CE  set   1,(ix+0)
00000623: DD 77 0E     ld    (ix+14),a
00000626: DD CB 00 56  bit   2,(ix+0)
0000062A: C0           ret   nz
0000062B: DD 7E 13     ld    a,(ix+19)
0000062E: FE 1F        cp    1Fh
00000630: C8           ret   z
00000631: 3A 0E 1D     ld    a,(1D0Eh)
00000634: DD CB 00 5E  bit   3,(ix+0)
00000638: 28 06        jr    z,640h
0000063A: DD CB 00 4E  bit   1,(ix+0)
0000063E: 20 04        jr    nz,644h
00000640: B7           or    a
00000641: CA 3B 07     jp    z,73Bh
00000644: B7           or    a
00000645: FA 59 06     jp    m,659h
00000648: DD CB 14 7E  bit   7,(ix+20)
0000064C: C0           ret   nz
0000064D: DD 7E 06     ld    a,(ix+6)
00000650: 3D           dec   a
00000651: F2 5D 06     jp    p,65Dh
00000654: DD CB 00 6E  bit   5,(ix+0)
00000658: C8           ret   z
00000659: DD 7E 06     ld    a,(ix+6)
0000065C: 3D           dec   a
0000065D: DD 6E 0E     ld    l,(ix+14)
00000660: DD 66 0F     ld    h,(ix+15)
00000663: FA 77 06     jp    m,677h
00000666: DD CB 00 46  bit   0,(ix+0)
0000066A: C3 77 06     jp    677h
0000066D: EB           ex    de,hl
0000066E: 2A 02 80     ld    hl,(8002h)
00000671: CD 4B 07     call  74Bh
00000674: CD 58 07     call  758h
00000677: DD 7E 0E     ld    a,(ix+14)
0000067A: DD B6 0F     or    (ix+15)
0000067D: CA 37 07     jp    z,737h
00000680: DD CB 00 46  bit   0,(ix+0)
00000684: C2 9E 06     jp    nz,69Eh
00000687: DD 7E 01     ld    a,(ix+1)
0000068A: E6 03        and   3
0000068C: C6 A4        add   a,0A4h
0000068E: 4F           ld    c,a
0000068F: 7C           ld    a,h
00000690: CD D2 0D     call  0DD2h
00000693: 0D           dec   c
00000694: 0D           dec   c
00000695: 0D           dec   c
00000696: 0D           dec   c
00000697: 7D           ld    a,l
00000698: CD D2 0D     call  0DD2h
0000069B: C3 DA 06     jp    6DAh
0000069E: DD 7E 01     ld    a,(ix+1)
000006A1: E6 07        and   7
000006A3: FE 02        cp    2
000006A5: C2 80 06     jp    nz,680h
000006A8: E5           push  hl
000006A9: C5           push  bc
000006AA: D5           push  de
000006AB: 06 04        ld    b,4
000006AD: DD CB 01 5E  bit   3,(ix+1)
000006B1: CA B9 06     jp    z,6B9h
000006B4: 11 1E 1D     ld    de,1D1Eh
000006B7: 18 03        jr    6BCh
000006B9: 11 1A 1D     ld    de,1D1Ah
000006BC: 21 2E 07     ld    hl,72Eh
000006BF: 1A           ld    a,(de)
000006C0: B7           or    a
000006C1: CA 09 07     jp    z,709h
000006C4: FE 01        cp    1
000006C6: CA 02 07     jp    z,702h
000006C9: FE 02        cp    2
000006CB: CA FB 06     jp    z,6FBh
000006CE: FE 03        cp    3
000006D0: CA F4 06     jp    z,6F4h
000006D3: 23           inc   hl
000006D4: 13           inc   de
000006D5: 10 E8        djnz  0E8h
000006D7: D1           pop   de
000006D8: C1           pop   bc
000006D9: E1           pop   hl
000006DA: 3A 0E 1D     ld    a,(1D0Eh)
000006DD: FE 80        cp    80h
000006DF: C0           ret   nz
000006E0: DD 7E 01     ld    a,(ix+1)
000006E3: E6 07        and   7
000006E5: 0E 28        ld    c,28h
000006E7: DD CB 00 4E  bit   1,(ix+0)
000006EB: CC D8 0D     call  z,0DD8h
000006EE: F6 F0        or    0F0h
000006F0: C3 D8 0D     jp    0DD8h
000006F3: C9           ret
000006F4: 7E           ld    a,(hl)
000006F5: D5           push  de
000006F6: 11 E4 01     ld    de,1E4h
000006F9: 18 19        jr    714h
000006FB: 7E           ld    a,(hl)
000006FC: D5           push  de
000006FD: 11 8E 01     ld    de,18Eh
00000700: 18 12        jr    714h
00000702: 7E           ld    a,(hl)
00000703: D5           push  de
00000704: 11 32 01     ld    de,132h
00000707: 18 0B        jr    714h
00000709: 7E           ld    a,(hl)
0000070A: D5           push  de
0000070B: E5           push  hl
0000070C: DD 6E 0E     ld    l,(ix+14)
0000070F: DD 66 0F     ld    h,(ix+15)
00000712: 18 08        jr    71Ch
00000714: E5           push  hl
00000715: DD 6E 0E     ld    l,(ix+14)
00000718: DD 66 0F     ld    h,(ix+15)
0000071B: 19           add   hl,de
0000071C: 4F           ld    c,a
0000071D: 7C           ld    a,h
0000071E: CD D8 0D     call  0DD8h
00000721: 0D           dec   c
00000722: 0D           dec   c
00000723: 0D           dec   c
00000724: 0D           dec   c
00000725: 7D           ld    a,l
00000726: CD D8 0D     call  0DD8h
00000729: E1           pop   hl
0000072A: D1           pop   de
0000072B: C3 D3 06     jp    6D3h
0000072E: AD           xor   l
0000072F: AE           xor   (hl)
00000730: AC           xor   h
00000731: A6           and   (hl)
00000732: DD CB 00 4E  bit   1,(ix+0)
00000736: C0           ret   nz
00000737: DD 36 13 1F  ld    (ix+19),1Fh
0000073B: DD CB 00 4E  bit   1,(ix+0)
0000073F: C0           ret   nz
00000740: DD 7E 01     ld    a,(ix+1)
00000743: E6 07        and   7
00000745: 0E 28        ld    c,28h
00000747: CD D8 0D     call  0DD8h
0000074A: C9           ret
0000074B: 4F           ld    c,a
0000074C: 06 00        ld    b,0
0000074E: 09           add   hl,bc
0000074F: 09           add   hl,bc
00000750: 7E           ld    a,(hl)
00000751: 23           inc   hl
00000752: 66           ld    h,(hl)
00000753: 6F           ld    l,a
00000754: C9           ret
00000755: DD 77 0D     ld    (ix+13),a
00000758: E5           push  hl
00000759: DD 4E 0D     ld    c,(ix+13)
0000075C: 06 00        ld    b,0
0000075E: 09           add   hl,bc
0000075F: 4D           ld    c,l
00000760: 44           ld    b,h
00000761: E1           pop   hl
00000762: 0A           ld    a,(bc)
00000763: CB 7F        bit   7,a
00000765: CA 7E 07     jp    z,77Eh
00000768: FE 82        cp    82h
0000076A: 28 0B        jr    z,777h
0000076C: FE 80        cp    80h
0000076E: 28 0B        jr    z,77Bh
00000770: 3E FF        ld    a,0FFh
00000772: DD 77 14     ld    (ix+20),a
00000775: E1           pop   hl
00000776: C9           ret
00000777: 03           inc   bc
00000778: 0A           ld    a,(bc)
00000779: 18 DA        jr    755h
0000077B: AF           xor   a
0000077C: 18 D7        jr    755h
0000077E: DD 34 0D     inc   (ix+13)
00000781: 6F           ld    l,a
00000782: 26 00        ld    h,0
00000784: 19           add   hl,de
00000785: 7C           ld    a,h
00000786: DD BE 10     cp    (ix+16)
00000789: 28 00        jr    z,78Bh
0000078B: DD 77 10     ld    (ix+16),a
0000078E: C9           ret
0000078F: DD 5E 03     ld    e,(ix+3)
00000792: DD 56 04     ld    d,(ix+4)
00000795: 1A           ld    a,(de)
00000796: 13           inc   de
00000797: FE E0        cp    0E0h
00000799: D2 30 08     jp    nc,830h
0000079C: DD CB 00 5E  bit   3,(ix+0)
000007A0: C2 0A 08     jp    nz,80Ah
000007A3: FE 80        cp    80h
000007A5: DA E1 07     jp    c,7E1h
000007A8: 20 00        jr    nz,7AAh
000007AA: CD 17 08     call  817h
000007AD: 7E           ld    a,(hl)
000007AE: DD 77 0E     ld    (ix+14),a
000007B1: 23           inc   hl
000007B2: 7E           ld    a,(hl)
000007B3: DD 77 0F     ld    (ix+15),a
000007B6: DD CB 00 6E  bit   5,(ix+0)
000007BA: CA D3 07     jp    z,7D3h
000007BD: 1A           ld    a,(de)
000007BE: 13           inc   de
000007BF: DD 77 12     ld    (ix+18),a
000007C2: DD 77 11     ld    (ix+17),a
000007C5: DD CB 00 5E  bit   3,(ix+0)
000007C9: 1A           ld    a,(de)
000007CA: 20 14        jr    nz,7E0h
000007CC: DD 77 11     ld    (ix+17),a
000007CF: 13           inc   de
000007D0: 1A           ld    a,(de)
000007D1: 18 0D        jr    7E0h
000007D3: 1A           ld    a,(de)
000007D4: B7           or    a
000007D5: F2 E0 07     jp    p,7E0h
000007D8: DD 7E 15     ld    a,(ix+21)
000007DB: DD 77 0A     ld    (ix+10),a
000007DE: 18 11        jr    7F1h
000007E0: 13           inc   de
000007E1: DD 46 02     ld    b,(ix+2)
000007E4: 05           dec   b
000007E5: 28 04        jr    z,7EBh
000007E7: 4F           ld    c,a
000007E8: 81           add   a,c
000007E9: 10 FD        djnz  0FDh
000007EB: DD 77 0A     ld    (ix+10),a
000007EE: DD 77 15     ld    (ix+21),a
000007F1: AF           xor   a
000007F2: DD 77 0C     ld    (ix+12),a
000007F5: DD 77 0D     ld    (ix+13),a
000007F8: DD 77 0B     ld    (ix+11),a
000007FB: DD 77 13     ld    (ix+19),a
000007FE: DD 77 14     ld    (ix+20),a
00000801: DD 73 03     ld    (ix+3),e
00000804: DD 72 04     ld    (ix+4),d
00000807: 3E 80        ld    a,80h
00000809: C9           ret
0000080A: 67           ld    h,a
0000080B: 1A           ld    a,(de)
0000080C: 13           inc   de
0000080D: 6F           ld    l,a
0000080E: DD 75 0E     ld    (ix+14),l
00000811: DD 74 0F     ld    (ix+15),h
00000814: C3 B6 07     jp    7B6h
00000817: D6 80        sub   80h
00000819: 28 03        jr    z,81Eh
0000081B: DD 86 05     add   a,(ix+5)
0000081E: 21 88 0E     ld    hl,0E88h
00000821: DD CB 01 7E  bit   7,(ix+1)
00000825: 20 03        jr    nz,82Ah
00000827: 21 1A 0F     ld    hl,0F1Ah
0000082A: 4F           ld    c,a
0000082B: 06 00        ld    b,0
0000082D: 09           add   hl,bc
0000082E: 09           add   hl,bc
0000082F: C9           ret
00000830: 21 46 08     ld    hl,846h
00000833: E5           push  hl
00000834: D6 E5        sub   0E5h
00000836: DA 35 0A     jp    c,0A35h
00000839: 21 4A 08     ld    hl,84Ah
0000083C: 87           add   a,a
0000083D: 4F           ld    c,a
0000083E: 06 00        ld    b,0
00000840: 09           add   hl,bc
00000841: 4E           ld    c,(hl)
00000842: 23           inc   hl
00000843: 66           ld    h,(hl)
00000844: 69           ld    l,c
00000845: E9           jp    hl
00000846: 13           inc   de
00000847: C3 95 07     jp    795h
0000084A: 80           add   a,b
0000084B: 08           ex    af,af'
0000084C: B3           or    e
0000084D: 09           add   hl,bc
0000084E: 87           add   a,a
0000084F: 08           ex    af,af'
00000850: 96           sub   (hl)
00000851: 08           ex    af,af'
00000852: 32 09 15     ld    (1509h),a
00000855: 09           add   hl,bc
00000856: 0E 09        ld    c,9
00000858: CA 08 CB     jp    z,0CB08h
0000085B: 08           ex    af,af'
0000085C: CC 08 DB     call  z,0DB08h
0000085F: 08           ex    af,af'
00000860: 3F           ccf
00000861: 09           add   hl,bc
00000862: 39           add   hl,sp
00000863: 09           add   hl,bc
00000864: 6F           ld    l,a
00000865: 0A           ld    a,(bc)
00000866: 35           dec   (hl)
00000867: 0A           ld    a,(bc)
00000868: 46           ld    b,(hl)
00000869: 0A           ld    a,(bc)
0000086A: 40           ld    b,b
0000086B: 0A           ld    a,(bc)
0000086C: 4B           ld    c,e
0000086D: 0A           ld    a,(bc)
0000086E: A9           xor   c
0000086F: 0C           inc   c
00000870: 7B           ld    a,e
00000871: 0C           inc   c
00000872: 96           sub   (hl)
00000873: 0C           inc   c
00000874: 30 0A        jr    nc,880h
00000876: 28 0A        jr    z,882h
00000878: 51           ld    d,c
00000879: 0A           ld    a,(bc)
0000087A: 60           ld    h,b
0000087B: 0A           ld    a,(bc)
0000087C: B2           or    d
0000087D: 08           ex    af,af'
0000087E: 07           rlca
0000087F: 09           add   hl,bc
00000880: 3E 01        ld    a,1
00000882: 32 08 1D     ld    (1D08h),a
00000885: 1B           dec   de
00000886: C9           ret
00000887: 1A           ld    a,(de)
00000888: 32 22 1D     ld    (1D22h),a
0000088B: 13           inc   de
0000088C: 1A           ld    a,(de)
0000088D: 32 23 1D     ld    (1D23h),a
00000890: 13           inc   de
00000891: 1A           ld    a,(de)
00000892: 32 24 1D     ld    (1D24h),a
00000895: C9           ret
00000896: DD CB 01 DE  set   3,(ix+1)
0000089A: DD CB 00 C6  set   0,(ix+0)
0000089E: 1A           ld    a,(de)
0000089F: 32 1E 1D     ld    (1D1Eh),a
000008A2: 13           inc   de
000008A3: 1A           ld    a,(de)
000008A4: 32 1F 1D     ld    (1D1Fh),a
000008A7: 13           inc   de
000008A8: 1A           ld    a,(de)
000008A9: 32 20 1D     ld    (1D20h),a
000008AC: 13           inc   de
000008AD: 1A           ld    a,(de)
000008AE: 32 21 1D     ld    (1D21h),a
000008B1: C9           ret
000008B2: DD CB 00 C6  set   0,(ix+0)
000008B6: 1A           ld    a,(de)
000008B7: 32 1A 1D     ld    (1D1Ah),a
000008BA: 13           inc   de
000008BB: 1A           ld    a,(de)
000008BC: 32 1B 1D     ld    (1D1Bh),a
000008BF: 13           inc   de
000008C0: 1A           ld    a,(de)
000008C1: 32 1C 1D     ld    (1D1Ch),a
000008C4: 13           inc   de
000008C5: 1A           ld    a,(de)
000008C6: 32 1D 1D     ld    (1D1Dh),a
000008C9: C9           ret
000008CA: C9           ret
000008CB: C9           ret
000008CC: 1A           ld    a,(de)
000008CD: FE 01        cp    1
000008CF: 20 05        jr    nz,8D6h
000008D1: DD CB 00 CE  set   1,(ix+0)
000008D5: C9           ret
000008D6: DD CB 00 8E  res   1,(ix+0)
000008DA: C9           ret
000008DB: DD 7E 01     ld    a,(ix+1)
000008DE: CB 7F        bit   7,a
000008E0: C0           ret   nz
000008E1: 1A           ld    a,(de)
000008E2: D5           push  de
000008E3: E5           push  hl
000008E4: C5           push  bc
000008E5: DD 77 07     ld    (ix+7),a
000008E8: 2A 06 80     ld    hl,(8006h)
000008EB: 87           add   a,a
000008EC: 06 00        ld    b,0
000008EE: 4F           ld    c,a
000008EF: 09           add   hl,bc
000008F0: 5E           ld    e,(hl)
000008F1: 23           inc   hl
000008F2: 56           ld    d,(hl)
000008F3: EB           ex    de,hl
000008F4: DD 7E 01     ld    a,(ix+1)
000008F7: E6 03        and   3
000008F9: 47           ld    b,a
000008FA: CD FC 0D     call  0DFCh
000008FD: C1           pop   bc
000008FE: E1           pop   hl
000008FF: D1           pop   de
00000900: DD 7E 08     ld    a,(ix+8)
00000903: B7           or    a
00000904: 20 3D        jr    nz,943h
00000906: C9           ret
00000907: DD 7E 16     ld    a,(ix+22)
0000090A: E6 3F        and   3Fh
0000090C: 18 0C        jr    91Ah
0000090E: DD 7E 16     ld    a,(ix+22)
00000911: E6 C7        and   0C7h
00000913: 18 05        jr    91Ah
00000915: DD 7E 16     ld    a,(ix+22)
00000918: E6 F0        and   0F0h
0000091A: DD 77 16     ld    (ix+22),a
0000091D: 1A           ld    a,(de)
0000091E: DD B6 16     or    (ix+22)
00000921: DD 77 16     ld    (ix+22),a
00000924: F5           push  af
00000925: DD 7E 01     ld    a,(ix+1)
00000928: E6 03        and   3
0000092A: C6 B4        add   a,0B4h
0000092C: 4F           ld    c,a
0000092D: F1           pop   af
0000092E: CD D2 0D     call  0DD2h
00000931: C9           ret
00000932: 1A           ld    a,(de)
00000933: 0E 22        ld    c,22h
00000935: CD D8 0D     call  0DD8h
00000938: C9           ret
00000939: DD CB 01 9E  res   3,(ix+1)
0000093D: 1B           dec   de
0000093E: C9           ret
0000093F: 1A           ld    a,(de)
00000940: DD 77 08     ld    (ix+8),a
00000943: DD 7E 17     ld    a,(ix+23)
00000946: E6 07        and   7
00000948: FE 04        cp    4
0000094A: CA 7F 09     jp    z,97Fh
0000094D: DA 95 09     jp    c,995h
00000950: FE 07        cp    7
00000952: DA 69 09     jp    c,969h
00000955: CD AB 09     call  9ABh
00000958: 4F           ld    c,a
00000959: DD 7E 08     ld    a,(ix+8)
0000095C: DD 86 18     add   a,(ix+24)
0000095F: DD 77 18     ld    (ix+24),a
00000962: FE 7F        cp    7Fh
00000964: 30 03        jr    nc,969h
00000966: CD D2 0D     call  0DD2h
00000969: CD AB 09     call  9ABh
0000096C: C6 04        add   a,4
0000096E: 4F           ld    c,a
0000096F: DD 7E 08     ld    a,(ix+8)
00000972: DD 86 1A     add   a,(ix+26)
00000975: DD 77 1A     ld    (ix+26),a
00000978: FE 7F        cp    7Fh
0000097A: 30 03        jr    nc,97Fh
0000097C: CD D2 0D     call  0DD2h
0000097F: CD AB 09     call  9ABh
00000982: C6 08        add   a,8
00000984: 4F           ld    c,a
00000985: DD 7E 08     ld    a,(ix+8)
00000988: DD 86 19     add   a,(ix+25)
0000098B: DD 77 19     ld    (ix+25),a
0000098E: FE 7F        cp    7Fh
00000990: 30 03        jr    nc,995h
00000992: CD D2 0D     call  0DD2h
00000995: CD AB 09     call  9ABh
00000998: C6 0C        add   a,0Ch
0000099A: 4F           ld    c,a
0000099B: DD 7E 08     ld    a,(ix+8)
0000099E: DD 86 1B     add   a,(ix+27)
000009A1: DD 77 1B     ld    (ix+27),a
000009A4: FE 7F        cp    7Fh
000009A6: D0           ret   nc
000009A7: CD D2 0D     call  0DD2h
000009AA: C9           ret
000009AB: DD 7E 01     ld    a,(ix+1)
000009AE: E6 03        and   3
000009B0: C6 40        add   a,40h
000009B2: C9           ret
000009B3: 1A           ld    a,(de)
000009B4: 32 25 1D     ld    (1D25h),a
000009B7: DD 7E 17     ld    a,(ix+23)
000009BA: E6 07        and   7
000009BC: FE 04        cp    4
000009BE: CA F3 09     jp    z,9F3h
000009C1: DA 09 0A     jp    c,0A09h
000009C4: FE 07        cp    7
000009C6: DA DD 09     jp    c,9DDh
000009C9: CD AB 09     call  9ABh
000009CC: 4F           ld    c,a
000009CD: 3A 25 1D     ld    a,(1D25h)
000009D0: DD 86 18     add   a,(ix+24)
000009D3: DD 77 18     ld    (ix+24),a
000009D6: FE 7F        cp    7Fh
000009D8: 30 03        jr    nc,9DDh
000009DA: CD D2 0D     call  0DD2h
000009DD: CD AB 09     call  9ABh
000009E0: C6 04        add   a,4
000009E2: 4F           ld    c,a
000009E3: 3A 25 1D     ld    a,(1D25h)
000009E6: DD 86 1A     add   a,(ix+26)
000009E9: DD 77 1A     ld    (ix+26),a
000009EC: FE 7F        cp    7Fh
000009EE: 30 03        jr    nc,9F3h
000009F0: CD D2 0D     call  0DD2h
000009F3: CD AB 09     call  9ABh
000009F6: C6 08        add   a,8
000009F8: 4F           ld    c,a
000009F9: 3A 25 1D     ld    a,(1D25h)
000009FC: DD 86 19     add   a,(ix+25)
000009FF: DD 77 19     ld    (ix+25),a
00000A02: FE 7F        cp    7Fh
00000A04: 30 03        jr    nc,0A09h
00000A06: CD D2 0D     call  0DD2h
00000A09: CD AB 09     call  9ABh
00000A0C: C6 0C        add   a,0Ch
00000A0E: 4F           ld    c,a
00000A0F: 3A 25 1D     ld    a,(1D25h)
00000A12: DD 86 08     add   a,(ix+8)
00000A15: DD 77 08     ld    (ix+8),a
00000A18: 3A 25 1D     ld    a,(1D25h)
00000A1B: DD 86 1B     add   a,(ix+27)
00000A1E: DD 77 1B     ld    (ix+27),a
00000A21: FE 7F        cp    7Fh
00000A23: D0           ret   nc
00000A24: CD D2 0D     call  0DD2h
00000A27: C9           ret
00000A28: 1A           ld    a,(de)
00000A29: DD 86 05     add   a,(ix+5)
00000A2C: DD 77 05     ld    (ix+5),a
00000A2F: C9           ret
00000A30: 1A           ld    a,(de)
00000A31: DD 77 02     ld    (ix+2),a
00000A34: C9           ret
00000A35: 1A           ld    a,(de)
00000A36: F6 E0        or    0E0h
00000A38: CD 63 11     call  1163h
00000A3B: 32 19 1D     ld    (1D19h),a
00000A3E: C9           ret
00000A3F: C9           ret
00000A40: 1A           ld    a,(de)
00000A41: 13           inc   de
00000A42: DD 77 07     ld    (ix+7),a
00000A45: C9           ret
00000A46: 1A           ld    a,(de)
00000A47: DD 77 06     ld    (ix+6),a
00000A4A: C9           ret
00000A4B: EB           ex    de,hl
00000A4C: 5E           ld    e,(hl)
00000A4D: 23           inc   hl
00000A4E: 56           ld    d,(hl)
00000A4F: 1B           dec   de
00000A50: C9           ret
00000A51: 1A           ld    a,(de)
00000A52: FE 01        cp    1
00000A54: 20 05        jr    nz,0A5Bh
00000A56: DD CB 00 EE  set   5,(ix+0)
00000A5A: C9           ret
00000A5B: DD CB 00 AE  res   5,(ix+0)
00000A5F: C9           ret
00000A60: 1A           ld    a,(de)
00000A61: FE 01        cp    1
00000A63: 20 05        jr    nz,0A6Ah
00000A65: DD CB 00 DE  set   3,(ix+0)
00000A69: C9           ret
00000A6A: DD CB 00 9E  res   3,(ix+0)
00000A6E: C9           ret
00000A6F: AF           xor   a
00000A70: 32 0A 1D     ld    (1D0Ah),a
00000A73: DD 77 00     ld    (ix+0),a
00000A76: DD 7E 01     ld    a,(ix+1)
00000A79: E6 07        and   7
00000A7B: FE 02        cp    2
00000A7D: CA A1 0A     jp    z,0AA1h
00000A80: FE 05        cp    5
00000A82: CA 2D 0B     jp    z,0B2Dh
00000A85: FE 06        cp    6
00000A87: CA C0 0B     jp    z,0BC0h
00000A8A: 21 20 10     ld    hl,1020h
00000A8D: 47           ld    b,a
00000A8E: DD CB 01 56  bit   2,(ix+1)
00000A92: CA 9B 0A     jp    z,0A9Bh
00000A95: CD 79 0E     call  0E79h
00000A98: C3 78 0C     jp    0C78h
00000A9B: CD 6A 0E     call  0E6Ah
00000A9E: C3 78 0C     jp    0C78h
00000AA1: 21 20 10     ld    hl,1020h
00000AA4: 06 02        ld    b,2
00000AA6: CD 6A 0E     call  0E6Ah
00000AA9: 21 A7 1D     ld    hl,1DA7h
00000AAC: CB 5E        bit   3,(hl)
00000AAE: CA 19 0B     jp    z,0B19h
00000AB1: 3E 03        ld    a,3
00000AB3: CD 45 07     call  745h
00000AB6: D5           push  de
00000AB7: E5           push  hl
00000AB8: C5           push  bc
00000AB9: 21 AD 1D     ld    hl,1DADh
00000ABC: 7E           ld    a,(hl)
00000ABD: 2A 06 80     ld    hl,(8006h)
00000AC0: 87           add   a,a
00000AC1: 06 00        ld    b,0
00000AC3: 4F           ld    c,a
00000AC4: 09           add   hl,bc
00000AC5: 5E           ld    e,(hl)
00000AC6: 23           inc   hl
00000AC7: 56           ld    d,(hl)
00000AC8: EB           ex    de,hl
00000AC9: 06 02        ld    b,2
00000ACB: CD 6A 0E     call  0E6Ah
00000ACE: 21 BD 1D     ld    hl,1DBDh
00000AD1: 7E           ld    a,(hl)
00000AD2: E6 07        and   7
00000AD4: FE 04        cp    4
00000AD6: CA F3 0A     jp    z,0AF3h
00000AD9: DA FC 0A     jp    c,0AFCh
00000ADC: FE 07        cp    7
00000ADE: DA EA 0A     jp    c,0AEAh
00000AE1: 0E 42        ld    c,42h
00000AE3: 21 BE 1D     ld    hl,1DBEh
00000AE6: 7E           ld    a,(hl)
00000AE7: CD D8 0D     call  0DD8h
00000AEA: 0E 46        ld    c,46h
00000AEC: 21 C0 1D     ld    hl,1DC0h
00000AEF: 7E           ld    a,(hl)
00000AF0: CD D8 0D     call  0DD8h
00000AF3: 0E 4A        ld    c,4Ah
00000AF5: 21 BF 1D     ld    hl,1DBFh
00000AF8: 7E           ld    a,(hl)
00000AF9: CD D8 0D     call  0DD8h
00000AFC: 0E 4E        ld    c,4Eh
00000AFE: 21 C1 1D     ld    hl,1DC1h
00000B01: 7E           ld    a,(hl)
00000B02: CD D8 0D     call  0DD8h
00000B05: 21 BC 1D     ld    hl,1DBCh
00000B08: 7E           ld    a,(hl)
00000B09: 0E B6        ld    c,0B6h
00000B0B: CD D8 0D     call  0DD8h
00000B0E: C1           pop   bc
00000B0F: E1           pop   hl
00000B10: D1           pop   de
00000B11: 21 A6 1D     ld    hl,1DA6h
00000B14: CB 96        res   2,(hl)
00000B16: C3 78 0C     jp    0C78h
00000B19: 0E B6        ld    c,0B6h
00000B1B: 3E C0        ld    a,0C0h
00000B1D: CD DD 0D     call  0DDDh
00000B20: 3E 02        ld    a,2
00000B22: CD 45 07     call  745h
00000B25: 21 A6 1D     ld    hl,1DA6h
00000B28: CB 96        res   2,(hl)
00000B2A: C3 79 0C     jp    0C79h
00000B2D: 21 20 10     ld    hl,1020h
00000B30: 06 01        ld    b,1
00000B32: CD 79 0E     call  0E79h
00000B35: 3E 05        ld    a,5
00000B37: CD 45 07     call  745h
00000B3A: D5           push  de
00000B3B: E5           push  hl
00000B3C: C5           push  bc
00000B3D: 21 66 1E     ld    hl,1E66h
00000B40: CB 7E        bit   7,(hl)
00000B42: 28 1C        jr    z,0B60h
00000B44: 21 6D 1E     ld    hl,1E6Dh
00000B47: 7E           ld    a,(hl)
00000B48: 2A 06 80     ld    hl,(8006h)
00000B4B: 87           add   a,a
00000B4C: 06 00        ld    b,0
00000B4E: 4F           ld    c,a
00000B4F: 09           add   hl,bc
00000B50: 5E           ld    e,(hl)
00000B51: 23           inc   hl
00000B52: 56           ld    d,(hl)
00000B53: EB           ex    de,hl
00000B54: 06 01        ld    b,1
00000B56: CD 79 0E     call  0E79h
00000B59: 21 66 1E     ld    hl,1E66h
00000B5C: CB 96        res   2,(hl)
00000B5E: 18 55        jr    0BB5h
00000B60: 21 0D 1E     ld    hl,1E0Dh
00000B63: 7E           ld    a,(hl)
00000B64: 2A 06 80     ld    hl,(8006h)
00000B67: 87           add   a,a
00000B68: 06 00        ld    b,0
00000B6A: 4F           ld    c,a
00000B6B: 09           add   hl,bc
00000B6C: 5E           ld    e,(hl)
00000B6D: 23           inc   hl
00000B6E: 56           ld    d,(hl)
00000B6F: EB           ex    de,hl
00000B70: 06 01        ld    b,1
00000B72: CD 79 0E     call  0E79h
00000B75: 21 1D 1E     ld    hl,1E1Dh
00000B78: 7E           ld    a,(hl)
00000B79: E6 07        and   7
00000B7B: FE 04        cp    4
00000B7D: CA 9A 0B     jp    z,0B9Ah
00000B80: DA A3 0B     jp    c,0BA3h
00000B83: FE 07        cp    7
00000B85: DA 91 0B     jp    c,0B91h
00000B88: 0E 41        ld    c,41h
00000B8A: 21 1E 1E     ld    hl,1E1Eh
00000B8D: 7E           ld    a,(hl)
00000B8E: CD EF 0D     call  0DEFh
00000B91: 0E 45        ld    c,45h
00000B93: 21 20 1E     ld    hl,1E20h
00000B96: 7E           ld    a,(hl)
00000B97: CD EF 0D     call  0DEFh
00000B9A: 0E 49        ld    c,49h
00000B9C: 21 1F 1E     ld    hl,1E1Fh
00000B9F: 7E           ld    a,(hl)
00000BA0: CD EF 0D     call  0DEFh
00000BA3: 0E 4D        ld    c,4Dh
00000BA5: 21 21 1E     ld    hl,1E21h
00000BA8: 7E           ld    a,(hl)
00000BA9: CD EF 0D     call  0DEFh
00000BAC: 21 1C 1E     ld    hl,1E1Ch
00000BAF: 7E           ld    a,(hl)
00000BB0: 0E B5        ld    c,0B5h
00000BB2: CD EF 0D     call  0DEFh
00000BB5: C1           pop   bc
00000BB6: E1           pop   hl
00000BB7: D1           pop   de
00000BB8: 21 06 1E     ld    hl,1E06h
00000BBB: CB 96        res   2,(hl)
00000BBD: C3 78 0C     jp    0C78h
00000BC0: 21 20 10     ld    hl,1020h
00000BC3: 06 02        ld    b,2
00000BC5: CD 79 0E     call  0E79h
00000BC8: 3E 06        ld    a,6
00000BCA: CD 45 07     call  745h
00000BCD: D5           push  de
00000BCE: E5           push  hl
00000BCF: C5           push  bc
00000BD0: 21 96 1E     ld    hl,1E96h
00000BD3: CB 7E        bit   7,(hl)
00000BD5: 28 1C        jr    z,0BF3h
00000BD7: 21 9D 1E     ld    hl,1E9Dh
00000BDA: 7E           ld    a,(hl)
00000BDB: 2A 06 80     ld    hl,(8006h)
00000BDE: 87           add   a,a
00000BDF: 06 00        ld    b,0
00000BE1: 4F           ld    c,a
00000BE2: 09           add   hl,bc
00000BE3: 5E           ld    e,(hl)
00000BE4: 23           inc   hl
00000BE5: 56           ld    d,(hl)
00000BE6: EB           ex    de,hl
00000BE7: 06 02        ld    b,2
00000BE9: CD 79 0E     call  0E79h
00000BEC: 21 96 1E     ld    hl,1E96h
00000BEF: CB 96        res   2,(hl)
00000BF1: 18 55        jr    0C48h
00000BF3: 21 3D 1E     ld    hl,1E3Dh
00000BF6: 7E           ld    a,(hl)
00000BF7: 2A 06 80     ld    hl,(8006h)
00000BFA: 87           add   a,a
00000BFB: 06 00        ld    b,0
00000BFD: 4F           ld    c,a
00000BFE: 09           add   hl,bc
00000BFF: 5E           ld    e,(hl)
00000C00: 23           inc   hl
00000C01: 56           ld    d,(hl)
00000C02: EB           ex    de,hl
00000C03: 06 02        ld    b,2
00000C05: CD 79 0E     call  0E79h
00000C08: 21 4D 1E     ld    hl,1E4Dh
00000C0B: 7E           ld    a,(hl)
00000C0C: E6 07        and   7
00000C0E: FE 04        cp    4
00000C10: CA 2D 0C     jp    z,0C2Dh
00000C13: DA 36 0C     jp    c,0C36h
00000C16: FE 07        cp    7
00000C18: DA 24 0C     jp    c,0C24h
00000C1B: 0E 42        ld    c,42h
00000C1D: 21 4E 1E     ld    hl,1E4Eh
00000C20: 7E           ld    a,(hl)
00000C21: CD EF 0D     call  0DEFh
00000C24: 0E 46        ld    c,46h
00000C26: 21 50 1E     ld    hl,1E50h
00000C29: 7E           ld    a,(hl)
00000C2A: CD EF 0D     call  0DEFh
00000C2D: 0E 4A        ld    c,4Ah
00000C2F: 21 4F 1E     ld    hl,1E4Fh
00000C32: 7E           ld    a,(hl)
00000C33: CD EF 0D     call  0DEFh
00000C36: 0E 4E        ld    c,4Eh
00000C38: 21 51 1E     ld    hl,1E51h
00000C3B: 7E           ld    a,(hl)
00000C3C: CD EF 0D     call  0DEFh
00000C3F: 21 4C 1E     ld    hl,1E4Ch
00000C42: 7E           ld    a,(hl)
00000C43: 0E B6        ld    c,0B6h
00000C45: CD EF 0D     call  0DEFh
00000C48: C1           pop   bc
00000C49: E1           pop   hl
00000C4A: D1           pop   de
00000C4B: 21 36 1E     ld    hl,1E36h
00000C4E: CB 96        res   2,(hl)
00000C50: C3 78 0C     jp    0C78h
00000C53: C6 1F        add   a,1Fh
00000C55: CD 63 11     call  1163h
00000C58: FE DF        cp    0DFh
00000C5A: DA 78 0C     jp    c,0C78h
00000C5D: 3A 19 1D     ld    a,(1D19h)
00000C60: CD 63 11     call  1163h
00000C63: 3E DF        ld    a,0DFh
00000C65: CD 63 11     call  1163h
00000C68: 3E FF        ld    a,0FFh
00000C6A: CD 63 11     call  1163h
00000C6D: 21 96 1E     ld    hl,1E96h
00000C70: CB 96        res   2,(hl)
00000C72: 21 39 1F     ld    hl,1F39h
00000C75: 3E 1F        ld    a,1Fh
00000C77: 77           ld    (hl),a
00000C78: E1           pop   hl
00000C79: E1           pop   hl
00000C7A: C9           ret
00000C7B: 1A           ld    a,(de)
00000C7C: 4F           ld    c,a
00000C7D: 13           inc   de
00000C7E: 1A           ld    a,(de)
00000C7F: 47           ld    b,a
00000C80: C5           push  bc
00000C81: DD E5        push  ix
00000C83: E1           pop   hl
00000C84: DD 35 09     dec   (ix+9)
00000C87: DD 4E 09     ld    c,(ix+9)
00000C8A: DD 35 09     dec   (ix+9)
00000C8D: 06 00        ld    b,0
00000C8F: 09           add   hl,bc
00000C90: 72           ld    (hl),d
00000C91: 2B           dec   hl
00000C92: 73           ld    (hl),e
00000C93: D1           pop   de
00000C94: 1B           dec   de
00000C95: C9           ret
00000C96: DD E5        push  ix
00000C98: E1           pop   hl
00000C99: DD 4E 09     ld    c,(ix+9)
00000C9C: 06 00        ld    b,0
00000C9E: 09           add   hl,bc
00000C9F: 5E           ld    e,(hl)
00000CA0: 23           inc   hl
00000CA1: 56           ld    d,(hl)
00000CA2: DD 34 09     inc   (ix+9)
00000CA5: DD 34 09     inc   (ix+9)
00000CA8: C9           ret
00000CA9: 1A           ld    a,(de)
00000CAA: 13           inc   de
00000CAB: C6 1C        add   a,1Ch
00000CAD: 4F           ld    c,a
00000CAE: 06 00        ld    b,0
00000CB0: DD E5        push  ix
00000CB2: E1           pop   hl
00000CB3: 09           add   hl,bc
00000CB4: 7E           ld    a,(hl)
00000CB5: B7           or    a
00000CB6: 20 02        jr    nz,0CBAh
00000CB8: 1A           ld    a,(de)
00000CB9: 77           ld    (hl),a
00000CBA: 13           inc   de
00000CBB: 35           dec   (hl)
00000CBC: C2 4B 0A     jp    nz,0A4Bh
00000CBF: 13           inc   de
00000CC0: C9           ret
00000CC1: AF           xor   a
00000CC2: 32 0A 1D     ld    (1D0Ah),a
00000CC5: 21 46 1D     ld    hl,1D46h
00000CC8: 11 47 1D     ld    de,1D47h
00000CCB: 01 3F 02     ld    bc,23Fh
00000CCE: 36 00        ld    (hl),0
00000CD0: ED B0        ldir
00000CD2: 21 EF 0F     ld    hl,0FEFh
00000CD5: 06 00        ld    b,0
00000CD7: CD 6A 0E     call  0E6Ah
00000CDA: 21 EF 0F     ld    hl,0FEFh
00000CDD: 06 00        ld    b,0
00000CDF: CD 79 0E     call  0E79h
00000CE2: 06 07        ld    b,7
00000CE4: AF           xor   a
00000CE5: 32 0C 1D     ld    (1D0Ch),a
00000CE8: 32 0D 1D     ld    (1D0Dh),a
00000CEB: 0E 28        ld    c,28h
00000CED: CD D8 0D     call  0DD8h
00000CF0: 3C           inc   a
00000CF1: 10 FA        djnz  0FAh
00000CF3: C9           ret
00000CF4: E5           push  hl
00000CF5: C5           push  bc
00000CF6: 21 C8 0D     ld    hl,0DC8h
00000CF9: 06 0B        ld    b,0Bh
00000CFB: 7E           ld    a,(hl)
00000CFC: CD 63 11     call  1163h
00000CFF: 23           inc   hl
00000D00: 10 F9        djnz  0F9h
00000D02: C1           pop   bc
00000D03: E1           pop   hl
00000D04: C9           ret
00000D05: C5           push  bc
00000D06: F5           push  af
00000D07: 06 03        ld    b,3
00000D09: 0E B4        ld    c,0B4h
00000D0B: AF           xor   a
00000D0C: CD DD 0D     call  0DDDh
00000D0F: 0C           inc   c
00000D10: 10 F9        djnz  0F9h
00000D12: 06 03        ld    b,3
00000D14: 0E B4        ld    c,0B4h
00000D16: AF           xor   a
00000D17: CD EF 0D     call  0DEFh
00000D1A: 0C           inc   c
00000D1B: 10 F9        djnz  0F9h
00000D1D: AF           xor   a
00000D1E: 06 07        ld    b,7
00000D20: 0E 28        ld    c,28h
00000D22: CD DD 0D     call  0DDDh
00000D25: 3C           inc   a
00000D26: 10 FA        djnz  0FAh
00000D28: F1           pop   af
00000D29: C1           pop   bc
00000D2A: C3 5D 11     jp    115Dh
00000D2D: 3A 0C 1D     ld    a,(1D0Ch)
00000D30: B7           or    a
00000D31: CA 3B 0D     jp    z,0D3Bh
00000D34: AF           xor   a
00000D35: 32 0C 1D     ld    (1D0Ch),a
00000D38: C3 C1 0C     jp    0CC1h
00000D3B: F5           push  af
00000D3C: C5           push  bc
00000D3D: D5           push  de
00000D3E: 21 5C 1D     ld    hl,1D5Ch
00000D41: 06 03        ld    b,3
00000D43: 0E B4        ld    c,0B4h
00000D45: 7E           ld    a,(hl)
00000D46: CD DD 0D     call  0DDDh
00000D49: 0C           inc   c
00000D4A: 11 30 00     ld    de,30h
00000D4D: 19           add   hl,de
00000D4E: 10 F5        djnz  0F5h
00000D50: 21 EC 1D     ld    hl,1DECh
00000D53: 06 03        ld    b,3
00000D55: 0E B4        ld    c,0B4h
00000D57: 7E           ld    a,(hl)
00000D58: CD EF 0D     call  0DEFh
00000D5B: 0C           inc   c
00000D5C: 11 30 00     ld    de,30h
00000D5F: 19           add   hl,de
00000D60: 10 F5        djnz  0F5h
00000D62: CD 74 0D     call  0D74h
00000D65: CD 90 0D     call  0D90h
00000D68: CD AC 0D     call  0DACh
00000D6B: D1           pop   de
00000D6C: C1           pop   bc
00000D6D: F1           pop   af
00000D6E: 3E 80        ld    a,80h
00000D70: 32 03 1D     ld    (1D03h),a
00000D73: C9           ret
00000D74: 21 A6 1D     ld    hl,1DA6h
00000D77: 7E           ld    a,(hl)
00000D78: CB 57        bit   2,a
00000D7A: C8           ret   z
00000D7B: 21 C6 1E     ld    hl,1EC6h
00000D7E: 7E           ld    a,(hl)
00000D7F: CB 7F        bit   7,a
00000D81: 21 DC 1E     ld    hl,1EDCh
00000D84: 20 03        jr    nz,0D89h
00000D86: 21 4C 1E     ld    hl,1E4Ch
00000D89: 7E           ld    a,(hl)
00000D8A: 0E B6        ld    c,0B6h
00000D8C: CD DD 0D     call  0DDDh
00000D8F: C9           ret
00000D90: 21 06 1E     ld    hl,1E06h
00000D93: 7E           ld    a,(hl)
00000D94: CB 57        bit   2,a
00000D96: C8           ret   z
00000D97: 21 F6 1E     ld    hl,1EF6h
00000D9A: 7E           ld    a,(hl)
00000D9B: CB 7F        bit   7,a
00000D9D: 21 0C 1F     ld    hl,1F0Ch
00000DA0: 20 03        jr    nz,0DA5h
00000DA2: 21 7C 1E     ld    hl,1E7Ch
00000DA5: 7E           ld    a,(hl)
00000DA6: 0E B5        ld    c,0B5h
00000DA8: CD EF 0D     call  0DEFh
00000DAB: C9           ret
00000DAC: 21 36 1E     ld    hl,1E36h
00000DAF: 7E           ld    a,(hl)
00000DB0: CB 57        bit   2,a
00000DB2: C8           ret   z
00000DB3: 21 26 1F     ld    hl,1F26h
00000DB6: 7E           ld    a,(hl)
00000DB7: CB 7F        bit   7,a
00000DB9: 21 3C 1F     ld    hl,1F3Ch
00000DBC: 20 03        jr    nz,0DC1h
00000DBE: 21 AC 1E     ld    hl,1EACh
00000DC1: 7E           ld    a,(hl)
00000DC2: 0E B6        ld    c,0B6h
00000DC4: CD EF 0D     call  0DEFh
00000DC7: C9           ret
00000DC8: 80           add   a,b
00000DC9: 00           nop
00000DCA: A0           and   b
00000DCB: 00           nop
00000DCC: C0           ret   nz
00000DCD: 00           nop
00000DCE: 9F           sbc   a,a
00000DCF: BF           cp    a
00000DD0: DF           rst   18h
00000DD1: FF           rst   38h
00000DD2: DD CB 01 56  bit   2,(ix+1)
00000DD6: 20 12        jr    nz,0DEAh
00000DD8: DD CB 00 56  bit   2,(ix+0)
00000DDC: C0           ret   nz
00000DDD: F5           push  af
00000DDE: 79           ld    a,c
00000DDF: 32 00 40     ld    (4000h),a
00000DE2: CD B1 11     call  11B1h
00000DE5: F1           pop   af
00000DE6: 32 01 40     ld    (4001h),a
00000DE9: C9           ret
00000DEA: DD CB 00 56  bit   2,(ix+0)
00000DEE: C0           ret   nz
00000DEF: F5           push  af
00000DF0: 79           ld    a,c
00000DF1: 32 02 40     ld    (4002h),a
00000DF4: CD B1 11     call  11B1h
00000DF7: F1           pop   af
00000DF8: 32 03 40     ld    (4003h),a
00000DFB: C9           ret
00000DFC: 7E           ld    a,(hl)
00000DFD: FE 83        cp    83h
00000DFF: C8           ret   z
00000E00: FE B0        cp    0B0h
00000E02: CC 34 0E     call  z,0E34h
00000E05: FE 40        cp    40h
00000E07: CC 3D 0E     call  z,0E3Dh
00000E0A: FE 48        cp    48h
00000E0C: CC 46 0E     call  z,0E46h
00000E0F: FE 44        cp    44h
00000E11: CC 4F 0E     call  z,0E4Fh
00000E14: FE 4C        cp    4Ch
00000E16: CC 58 0E     call  z,0E58h
00000E19: FE B4        cp    0B4h
00000E1B: CC 61 0E     call  z,0E61h
00000E1E: 80           add   a,b
00000E1F: 4F           ld    c,a
00000E20: 23           inc   hl
00000E21: 7E           ld    a,(hl)
00000E22: DD CB 01 56  bit   2,(ix+1)
00000E26: C4 EA 0D     call  nz,0DEAh
00000E29: DD CB 01 56  bit   2,(ix+1)
00000E2D: CC D8 0D     call  z,0DD8h
00000E30: 23           inc   hl
00000E31: C3 FC 0D     jp    0DFCh
00000E34: F5           push  af
00000E35: 23           inc   hl
00000E36: 7E           ld    a,(hl)
00000E37: DD 77 17     ld    (ix+23),a
00000E3A: 2B           dec   hl
00000E3B: F1           pop   af
00000E3C: C9           ret
00000E3D: F5           push  af
00000E3E: 23           inc   hl
00000E3F: 7E           ld    a,(hl)
00000E40: DD 77 18     ld    (ix+24),a
00000E43: 2B           dec   hl
00000E44: F1           pop   af
00000E45: C9           ret
00000E46: F5           push  af
00000E47: 23           inc   hl
00000E48: 7E           ld    a,(hl)
00000E49: DD 77 19     ld    (ix+25),a
00000E4C: 2B           dec   hl
00000E4D: F1           pop   af
00000E4E: C9           ret
00000E4F: F5           push  af
00000E50: 23           inc   hl
00000E51: 7E           ld    a,(hl)
00000E52: DD 77 1A     ld    (ix+26),a
00000E55: 2B           dec   hl
00000E56: F1           pop   af
00000E57: C9           ret
00000E58: F5           push  af
00000E59: 23           inc   hl
00000E5A: 7E           ld    a,(hl)
00000E5B: DD 77 1B     ld    (ix+27),a
00000E5E: 2B           dec   hl
00000E5F: F1           pop   af
00000E60: C9           ret
00000E61: F5           push  af
00000E62: 23           inc   hl
00000E63: 7E           ld    a,(hl)
00000E64: DD 77 16     ld    (ix+22),a
00000E67: 2B           dec   hl
00000E68: F1           pop   af
00000E69: C9           ret
00000E6A: 7E           ld    a,(hl)
00000E6B: FE 83        cp    83h
00000E6D: C8           ret   z
00000E6E: 80           add   a,b
00000E6F: 4F           ld    c,a
00000E70: 23           inc   hl
00000E71: 7E           ld    a,(hl)
00000E72: CD D8 0D     call  0DD8h
00000E75: 23           inc   hl
00000E76: C3 6A 0E     jp    0E6Ah
00000E79: 7E           ld    a,(hl)
00000E7A: FE 83        cp    83h
00000E7C: C8           ret   z
00000E7D: 80           add   a,b
00000E7E: 4F           ld    c,a
00000E7F: 23           inc   hl
00000E80: 7E           ld    a,(hl)
00000E81: CD EA 0D     call  0DEAh
00000E84: 23           inc   hl
00000E85: C3 79 0E     jp    0E79h
00000E88: 00           nop
00000E89: 00           nop
00000E8A: F8           ret   m
00000E8B: 03           inc   bc
00000E8C: BF           cp    a
00000E8D: 03           inc   bc
00000E8E: 89           adc   a,c
00000E8F: 03           inc   bc
00000E90: 56           ld    d,(hl)
00000E91: 03           inc   bc
00000E92: 26 03        ld    h,3
00000E94: FA 02 CE     jp    m,0CE02h
00000E97: 02           ld    (bc),a
00000E98: A6           and   (hl)
00000E99: 02           ld    (bc),a
00000E9A: 80           add   a,b
00000E9B: 02           ld    (bc),a
00000E9C: 5C           ld    e,h
00000E9D: 02           ld    (bc),a
00000E9E: 3A 02 1A     ld    a,(1A02h)
00000EA1: 02           ld    (bc),a
00000EA2: FC 01 DF     call  m,0DF01h
00000EA5: 01 C4 01     ld    bc,1C4h
00000EA8: AB           xor   e
00000EA9: 01 93 01     ld    bc,193h
00000EAC: 7D           ld    a,l
00000EAD: 01 67 01     ld    bc,167h
00000EB0: 53           ld    d,e
00000EB1: 01 40 01     ld    bc,140h
00000EB4: 2E 01        ld    l,1
00000EB6: 1D           dec   e
00000EB7: 01 0D 01     ld    bc,10Dh
00000EBA: FE 00        cp    0
00000EBC: F0           ret   p
00000EBD: 00           nop
00000EBE: E2 00 D6     jp    po,0D600h
00000EC1: 00           nop
00000EC2: CA 00 BE     jp    z,0BE00h
00000EC5: 00           nop
00000EC6: B4           or    h
00000EC7: 00           nop
00000EC8: AA           xor   d
00000EC9: 00           nop
00000ECA: A0           and   b
00000ECB: 00           nop
00000ECC: 97           sub   a
00000ECD: 00           nop
00000ECE: 8F           adc   a,a
00000ECF: 00           nop
00000ED0: 87           add   a,a
00000ED1: 00           nop
00000ED2: 7F           ld    a,a
00000ED3: 00           nop
00000ED4: 78           ld    a,b
00000ED5: 00           nop
00000ED6: 71           ld    (hl),c
00000ED7: 00           nop
00000ED8: 6B           ld    l,e
00000ED9: 00           nop
00000EDA: 65           ld    h,l
00000EDB: 00           nop
00000EDC: 5F           ld    e,a
00000EDD: 00           nop
00000EDE: 5A           ld    e,d
00000EDF: 00           nop
00000EE0: 55           ld    d,l
00000EE1: 00           nop
00000EE2: 50           ld    d,b
00000EE3: 00           nop
00000EE4: 4B           ld    c,e
00000EE5: 00           nop
00000EE6: 47           ld    b,a
00000EE7: 00           nop
00000EE8: 43           ld    b,e
00000EE9: 00           nop
00000EEA: 40           ld    b,b
00000EEB: 00           nop
00000EEC: 3C           inc   a
00000EED: 00           nop
00000EEE: 3A 00 36     ld    a,(3600h)
00000EF1: 00           nop
00000EF2: 33           inc   sp
00000EF3: 00           nop
00000EF4: 30 00        jr    nc,0EF6h
00000EF6: 2D           dec   l
00000EF7: 00           nop
00000EF8: 2B           dec   hl
00000EF9: 00           nop
00000EFA: 28 00        jr    z,0EFCh
00000EFC: 25           dec   h
00000EFD: 00           nop
00000EFE: 23           inc   hl
00000EFF: 00           nop
00000F00: 21 00 1F     ld    hl,1F00h
00000F03: 00           nop
00000F04: 1E 00        ld    e,0
00000F06: 1B           dec   de
00000F07: 00           nop
00000F08: 1A           ld    a,(de)
00000F09: 00           nop
00000F0A: 19           add   hl,de
00000F0B: 00           nop
00000F0C: 17           rla
00000F0D: 00           nop
00000F0E: 16 00        ld    d,0
00000F10: 15           dec   d
00000F11: 00           nop
00000F12: 14           inc   d
00000F13: 00           nop
00000F14: 13           inc   de
00000F15: 00           nop
00000F16: 12           ld    (de),a
00000F17: 00           nop
00000F18: 11 00 00     ld    de,0
00000F1B: 00           nop
00000F1C: 69           ld    l,c
00000F1D: 0A           ld    a,(bc)
00000F1E: 8D           adc   a,l
00000F1F: 0A           ld    a,(bc)
00000F20: B4           or    h
00000F21: 0A           ld    a,(bc)
00000F22: DD 0A        ld    a,(bc)
00000F24: 09           add   hl,bc
00000F25: 0B           dec   bc
00000F26: 37           scf
00000F27: 0B           dec   bc
00000F28: 68           ld    l,b
00000F29: 0B           dec   bc
00000F2A: 9C           sbc   a,h
00000F2B: 0B           dec   bc
00000F2C: D3 0B        out   0Bh
00000F2E: 0D           dec   c
00000F2F: 0C           inc   c
00000F30: 4B           ld    c,e
00000F31: 0C           inc   c
00000F32: 8C           adc   a,h
00000F33: 0C           inc   c
00000F34: 69           ld    l,c
00000F35: 12           ld    (de),a
00000F36: 8D           adc   a,l
00000F37: 12           ld    (de),a
00000F38: B4           or    h
00000F39: 12           ld    (de),a
00000F3A: DD 12        ld    (de),a
00000F3C: 09           add   hl,bc
00000F3D: 13           inc   de
00000F3E: 37           scf
00000F3F: 13           inc   de
00000F40: 68           ld    l,b
00000F41: 13           inc   de
00000F42: 9C           sbc   a,h
00000F43: 13           inc   de
00000F44: D3 13        out   13h
00000F46: 0D           dec   c
00000F47: 14           inc   d
00000F48: 4B           ld    c,e
00000F49: 14           inc   d
00000F4A: 8C           adc   a,h
00000F4B: 14           inc   d
00000F4C: 69           ld    l,c
00000F4D: 1A           ld    a,(de)
00000F4E: 8D           adc   a,l
00000F4F: 1A           ld    a,(de)
00000F50: B4           or    h
00000F51: 1A           ld    a,(de)
00000F52: DD 1A        ld    a,(de)
00000F54: 09           add   hl,bc
00000F55: 1B           dec   de
00000F56: 37           scf
00000F57: 1B           dec   de
00000F58: 68           ld    l,b
00000F59: 1B           dec   de
00000F5A: 9C           sbc   a,h
00000F5B: 1B           dec   de
00000F5C: D3 1B        out   1Bh
00000F5E: 0D           dec   c
00000F5F: 1C           inc   e
00000F60: 4B           ld    c,e
00000F61: 1C           inc   e
00000F62: 8C           adc   a,h
00000F63: 1C           inc   e
00000F64: 69           ld    l,c
00000F65: 22 8D 22     ld    (228Dh),hl
00000F68: B4           or    h
00000F69: 22 DD 22     ld    (22DDh),hl
00000F6C: 09           add   hl,bc
00000F6D: 23           inc   hl
00000F6E: 37           scf
00000F6F: 23           inc   hl
00000F70: 68           ld    l,b
00000F71: 23           inc   hl
00000F72: 9C           sbc   a,h
00000F73: 23           inc   hl
00000F74: D3 23        out   23h
00000F76: 0D           dec   c
00000F77: 24           inc   h
00000F78: 4B           ld    c,e
00000F79: 24           inc   h
00000F7A: 8C           adc   a,h
00000F7B: 24           inc   h
00000F7C: 69           ld    l,c
00000F7D: 2A 8D 2A     ld    hl,(2A8Dh)
00000F80: B4           or    h
00000F81: 2A DD 2A     ld    hl,(2ADDh)
00000F84: 09           add   hl,bc
00000F85: 2B           dec   hl
00000F86: 37           scf
00000F87: 2B           dec   hl
00000F88: 68           ld    l,b
00000F89: 2B           dec   hl
00000F8A: 9C           sbc   a,h
00000F8B: 2B           dec   hl
00000F8C: D3 2B        out   2Bh
00000F8E: 0D           dec   c
00000F8F: 2C           inc   l
00000F90: 4B           ld    c,e
00000F91: 2C           inc   l
00000F92: 8C           adc   a,h
00000F93: 2C           inc   l
00000F94: 69           ld    l,c
00000F95: 32 8D 32     ld    (328Dh),a
00000F98: B4           or    h
00000F99: 32 DD 32     ld    (32DDh),a
00000F9C: 09           add   hl,bc
00000F9D: 33           inc   sp
00000F9E: 37           scf
00000F9F: 33           inc   sp
00000FA0: 68           ld    l,b
00000FA1: 33           inc   sp
00000FA2: 9C           sbc   a,h
00000FA3: 33           inc   sp
00000FA4: D3 33        out   33h
00000FA6: 0D           dec   c
00000FA7: 34           inc   (hl)
00000FA8: 4B           ld    c,e
00000FA9: 34           inc   (hl)
00000FAA: 8C           adc   a,h
00000FAB: 34           inc   (hl)
00000FAC: 69           ld    l,c
00000FAD: 3A 8D 3A     ld    a,(3A8Dh)
00000FB0: B4           or    h
00000FB1: 3A DD 3A     ld    a,(3ADDh)
00000FB4: 09           add   hl,bc
00000FB5: 3B           dec   sp
00000FB6: 37           scf
00000FB7: 3B           dec   sp
00000FB8: 68           ld    l,b
00000FB9: 3B           dec   sp
00000FBA: 9C           sbc   a,h
00000FBB: 3B           dec   sp
00000FBC: D3 3B        out   3Bh
00000FBE: 0D           dec   c
00000FBF: 3C           inc   a
00000FC0: 4B           ld    c,e
00000FC1: 3C           inc   a
00000FC2: 8C           adc   a,h
00000FC3: 3C           inc   a
00000FC4: 21 00 24     ld    hl,2400h
00000FC7: 00           nop
00000FC8: 25           dec   h
00000FC9: 00           nop
00000FCA: 26 E5        ld    h,0E5h
00000FCC: 27           daa
00000FCD: 30 28        jr    nc,0FF7h
00000FCF: 00           nop
00000FD0: 28 01        jr    z,0FD3h
00000FD2: 28 02        jr    z,0FD6h
00000FD4: 2D           dec   l
00000FD5: 00           nop
00000FD6: 90           sub   b
00000FD7: 00           nop
00000FD8: 91           sub   c
00000FD9: 00           nop
00000FDA: 92           sub   d
00000FDB: 00           nop
00000FDC: 94           sub   h
00000FDD: 00           nop
00000FDE: 95           sub   l
00000FDF: 00           nop
00000FE0: 96           sub   (hl)
00000FE1: 00           nop
00000FE2: 98           sbc   a,b
00000FE3: 00           nop
00000FE4: 99           sbc   a,c
00000FE5: 00           nop
00000FE6: 9A           sbc   a,d
00000FE7: 00           nop
00000FE8: 9C           sbc   a,h
00000FE9: 00           nop
00000FEA: 9D           sbc   a,l
00000FEB: 00           nop
00000FEC: 9E           sbc   a,(hl)
00000FED: 00           nop
00000FEE: 83           add   a,e
00000FEF: 40           ld    b,b
00000FF0: 7F           ld    a,a
00000FF1: 41           ld    b,c
00000FF2: 7F           ld    a,a
00000FF3: 42           ld    b,d
00000FF4: 7F           ld    a,a
00000FF5: 44           ld    b,h
00000FF6: 7F           ld    a,a
00000FF7: 45           ld    b,l
00000FF8: 7F           ld    a,a
00000FF9: 46           ld    b,(hl)
00000FFA: 7F           ld    a,a
00000FFB: 48           ld    c,b
00000FFC: 7F           ld    a,a
00000FFD: 49           ld    c,c
00000FFE: 7F           ld    a,a
00000FFF: 4A           ld    c,d
00001000: 7F           ld    a,a
00001001: 4C           ld    c,h
00001002: 7F           ld    a,a
00001003: 4D           ld    c,l
00001004: 7F           ld    a,a
00001005: 4E           ld    c,(hl)
00001006: 7F           ld    a,a
00001007: 80           add   a,b
00001008: FF           rst   38h
00001009: 84           add   a,h
0000100A: FF           rst   38h
0000100B: 88           adc   a,b
0000100C: FF           rst   38h
0000100D: 8C           adc   a,h
0000100E: FF           rst   38h
0000100F: 81           add   a,c
00001010: FF           rst   38h
00001011: 85           add   a,l
00001012: FF           rst   38h
00001013: 89           adc   a,c
00001014: FF           rst   38h
00001015: 8D           adc   a,l
00001016: FF           rst   38h
00001017: 82           add   a,d
00001018: FF           rst   38h
00001019: 86           add   a,(hl)
0000101A: FF           rst   38h
0000101B: 8A           adc   a,d
0000101C: FF           rst   38h
0000101D: 8E           adc   a,(hl)
0000101E: FF           rst   38h
0000101F: 83           add   a,e
00001020: 80           add   a,b
00001021: FF           rst   38h
00001022: 84           add   a,h
00001023: FF           rst   38h
00001024: 88           adc   a,b
00001025: FF           rst   38h
00001026: 8C           adc   a,h
00001027: FF           rst   38h
00001028: 40           ld    b,b
00001029: 7F           ld    a,a
0000102A: 44           ld    b,h
0000102B: 7F           ld    a,a
0000102C: 48           ld    c,b
0000102D: 7F           ld    a,a
0000102E: 4C           ld    c,h
0000102F: 7F           ld    a,a
00001030: 83           add   a,e
00001031: 3A 03 1D     ld    a,(1D03h)
00001034: CB 7F        bit   7,a
00001036: CA C1 0C     jp    z,0CC1h
00001039: FE 90        cp    90h
0000103B: DA 5C 10     jp    c,105Ch
0000103E: FE CF        cp    0CFh
00001040: DA BD 10     jp    c,10BDh
00001043: FE E0        cp    0E0h
00001045: DA 80 10     jp    c,1080h
00001048: FE E4        cp    0E4h
0000104A: D2 C1 0C     jp    nc,0CC1h
0000104D: D6 E0        sub   0E0h
0000104F: 87           add   a,a
00001050: 4F           ld    c,a
00001051: 06 00        ld    b,0
00001053: 21 3D 15     ld    hl,153Dh
00001056: 09           add   hl,bc
00001057: 7E           ld    a,(hl)
00001058: 23           inc   hl
00001059: 66           ld    h,(hl)
0000105A: 6F           ld    l,a
0000105B: E9           jp    hl
0000105C: D6 81        sub   81h
0000105E: F8           ret   m
0000105F: F5           push  af
00001060: CD C1 0C     call  0CC1h
00001063: F1           pop   af
00001064: 06 00        ld    b,0
00001066: 4F           ld    c,a
00001067: 21 C0 14     ld    hl,14C0h
0000106A: 09           add   hl,bc
0000106B: F5           push  af
0000106C: 7E           ld    a,(hl)
0000106D: 32 01 1D     ld    (1D01h),a
00001070: 32 02 1D     ld    (1D02h),a
00001073: 11 46 1D     ld    de,1D46h
00001076: 2A 00 80     ld    hl,(8000h)
00001079: F1           pop   af
0000107A: CD A8 11     call  11A8h
0000107D: C3 2B 11     jp    112Bh
00001080: 21 CF 14     ld    hl,14CFh
00001083: D6 D0        sub   0D0h
00001085: CD A8 11     call  11A8h
00001088: 60           ld    h,b
00001089: 69           ld    l,c
0000108A: 23           inc   hl
0000108B: 23           inc   hl
0000108C: 0A           ld    a,(bc)
0000108D: FE 01        cp    1
0000108F: 20 10        jr    nz,10A1h
00001091: 7E           ld    a,(hl)
00001092: FE 02        cp    2
00001094: CA AB 10     jp    z,10ABh
00001097: FE 05        cp    5
00001099: CA B1 10     jp    z,10B1h
0000109C: FE 06        cp    6
0000109E: CA B7 10     jp    z,10B7h
000010A1: FE 02        cp    2
000010A3: CA B1 10     jp    z,10B1h
000010A6: FE 03        cp    3
000010A8: CA AB 10     jp    z,10ABh
000010AB: 11 36 1E     ld    de,1E36h
000010AE: C3 2B 11     jp    112Bh
000010B1: 11 66 1E     ld    de,1E66h
000010B4: C3 2B 11     jp    112Bh
000010B7: 11 96 1E     ld    de,1E96h
000010BA: C3 2B 11     jp    112Bh
000010BD: D6 90        sub   90h
000010BF: 21 D7 14     ld    hl,14D7h
000010C2: CD A8 11     call  11A8h
000010C5: 60           ld    h,b
000010C6: 69           ld    l,c
000010C7: 23           inc   hl
000010C8: 23           inc   hl
000010C9: 0A           ld    a,(bc)
000010CA: FE 01        cp    1
000010CC: 20 10        jr    nz,10DEh
000010CE: 7E           ld    a,(hl)
000010CF: FE 02        cp    2
000010D1: CA E8 10     jp    z,10E8h
000010D4: FE 05        cp    5
000010D6: CA F3 10     jp    z,10F3h
000010D9: FE 06        cp    6
000010DB: CA FE 10     jp    z,10FEh
000010DE: FE 02        cp    2
000010E0: CA 09 11     jp    z,1109h
000010E3: FE 03        cp    3
000010E5: CA 19 11     jp    z,1119h
000010E8: 11 C6 1E     ld    de,1EC6h
000010EB: 21 A6 1D     ld    hl,1DA6h
000010EE: CB D6        set   2,(hl)
000010F0: C3 2B 11     jp    112Bh
000010F3: 11 F6 1E     ld    de,1EF6h
000010F6: 21 06 1E     ld    hl,1E06h
000010F9: CB D6        set   2,(hl)
000010FB: C3 2B 11     jp    112Bh
000010FE: 11 26 1F     ld    de,1F26h
00001101: 21 36 1E     ld    hl,1E36h
00001104: CB D6        set   2,(hl)
00001106: C3 2B 11     jp    112Bh
00001109: 11 F6 1E     ld    de,1EF6h
0000110C: 21 06 1E     ld    hl,1E06h
0000110F: CB D6        set   2,(hl)
00001111: 21 36 1E     ld    hl,1E36h
00001114: CB D6        set   2,(hl)
00001116: C3 2B 11     jp    112Bh
00001119: 11 C6 1E     ld    de,1EC6h
0000111C: 21 A6 1D     ld    hl,1DA6h
0000111F: CB D6        set   2,(hl)
00001121: 21 06 1E     ld    hl,1E06h
00001124: CB D6        set   2,(hl)
00001126: 21 36 1E     ld    hl,1E36h
00001129: CB D6        set   2,(hl)
0000112B: 60           ld    h,b
0000112C: 69           ld    l,c
0000112D: 46           ld    b,(hl)
0000112E: 23           inc   hl
0000112F: C5           push  bc
00001130: E5           push  hl
00001131: DD E1        pop   ix
00001133: ED A0        ldi
00001135: ED A0        ldi
00001137: ED A0        ldi
00001139: ED A0        ldi
0000113B: ED A0        ldi
0000113D: ED A0        ldi
0000113F: ED A0        ldi
00001141: ED A0        ldi
00001143: ED A0        ldi
00001145: 3E 30        ld    a,30h
00001147: 12           ld    (de),a
00001148: 13           inc   de
00001149: 3E 01        ld    a,1
0000114B: 12           ld    (de),a
0000114C: 13           inc   de
0000114D: AF           xor   a
0000114E: 12           ld    (de),a
0000114F: 13           inc   de
00001150: 12           ld    (de),a
00001151: 13           inc   de
00001152: 12           ld    (de),a
00001153: E5           push  hl
00001154: 21 23 00     ld    hl,23h
00001157: 19           add   hl,de
00001158: EB           ex    de,hl
00001159: E1           pop   hl
0000115A: C1           pop   bc
0000115B: 10 D2        djnz  0D2h
0000115D: 3E 80        ld    a,80h
0000115F: 32 03 1D     ld    (1D03h),a
00001162: C9           ret
00001163: F5           push  af
00001164: AF           xor   a
00001165: 32 00 60     ld    (6000h),a
00001168: 32 00 60     ld    (6000h),a
0000116B: 32 00 60     ld    (6000h),a
0000116E: 32 00 60     ld    (6000h),a
00001171: 32 00 60     ld    (6000h),a
00001174: 32 00 60     ld    (6000h),a
00001177: 32 00 60     ld    (6000h),a
0000117A: 3E 01        ld    a,1
0000117C: 32 00 60     ld    (6000h),a
0000117F: 32 00 60     ld    (6000h),a
00001182: F1           pop   af
00001183: 32 11 80     ld    (8011h),a
00001186: F5           push  af
00001187: AF           xor   a
00001188: 32 00 60     ld    (6000h),a
0000118B: 3E 01        ld    a,1
0000118D: 32 00 60     ld    (6000h),a
00001190: AF           xor   a
00001191: 32 00 60     ld    (6000h),a
00001194: 32 00 60     ld    (6000h),a
00001197: 32 00 60     ld    (6000h),a
0000119A: 32 00 60     ld    (6000h),a
0000119D: 32 00 60     ld    (6000h),a
000011A0: 32 00 60     ld    (6000h),a
000011A3: 32 00 60     ld    (6000h),a
000011A6: F1           pop   af
000011A7: C9           ret
000011A8: 87           add   a,a
000011A9: 06 00        ld    b,0
000011AB: 4F           ld    c,a
000011AC: 09           add   hl,bc
000011AD: 4E           ld    c,(hl)
000011AE: 23           inc   hl
000011AF: 46           ld    b,(hl)
000011B0: C9           ret
000011B1: E5           push  hl
000011B2: E1           pop   hl
000011B3: C9           ret
000011B4: 21 F3 11     ld    hl,11F3h
000011B7: 01 68 02     ld    bc,268h
000011BA: 3E 40        ld    a,40h
000011BC: 32 0F 1D     ld    (1D0Fh),a
000011BF: F5           push  af
000011C0: C5           push  bc
000011C1: CD E2 0C     call  0CE2h
000011C4: C1           pop   bc
000011C5: F1           pop   af
000011C6: C5           push  bc
000011C7: 3E 80        ld    a,80h
000011C9: 0E 2B        ld    c,2Bh
000011CB: CD D8 0D     call  0DD8h
000011CE: C1           pop   bc
000011CF: 3A 0F 1D     ld    a,(1D0Fh)
000011D2: C5           push  bc
000011D3: 47           ld    b,a
000011D4: 10 FE        djnz  0FEh
000011D6: C1           pop   bc
000011D7: F5           push  af
000011D8: C5           push  bc
000011D9: 7E           ld    a,(hl)
000011DA: 0E 2A        ld    c,2Ah
000011DC: CD D8 0D     call  0DD8h
000011DF: C1           pop   bc
000011E0: 23           inc   hl
000011E1: 0B           dec   bc
000011E2: 78           ld    a,b
000011E3: B1           or    c
000011E4: 28 03        jr    z,11E9h
000011E6: F1           pop   af
000011E7: 18 E9        jr    11D2h
000011E9: F1           pop   af
000011EA: AF           xor   a
000011EB: 0E 2B        ld    c,2Bh
000011ED: CD D8 0D     call  0DD8h
000011F0: C3 5D 11     jp    115Dh
000011F3: 7B           ld    a,e
000011F4: 7A           ld    a,d
000011F5: 7C           ld    a,h
000011F6: 82           add   a,d
000011F7: 82           add   a,d
000011F8: 7F           ld    a,a
000011F9: 7D           ld    a,l
000011FA: 7F           ld    a,a
000011FB: 75           ld    (hl),l
000011FC: 73           ld    (hl),e
000011FD: 7B           ld    a,e
000011FE: 7A           ld    a,d
000011FF: 7D           ld    a,l
00001200: 87           add   a,a
00001201: 84           add   a,h
00001202: 7E           ld    a,(hl)
00001203: 7E           ld    a,(hl)
00001204: 7F           ld    a,a
00001205: 6C           ld    l,h
00001206: 70           ld    (hl),b
00001207: 7C           ld    a,h
00001208: 7B           ld    a,e
00001209: 81           add   a,c
0000120A: 8C           adc   a,h
0000120B: 86           add   a,(hl)
0000120C: 7B           ld    a,e
0000120D: 7F           ld    a,a
0000120E: 79           ld    a,c
0000120F: 64           ld    h,h
00001210: 71           ld    (hl),c
00001211: 7F           ld    a,a
00001212: 7D           ld    a,l
00001213: 87           add   a,a
00001214: 91           sub   c
00001215: 84           add   a,h
00001216: 78           ld    a,b
00001217: 80           add   a,b
00001218: 73           ld    (hl),e
00001219: 5F           ld    e,a
0000121A: 74           ld    (hl),h
0000121B: 81           add   a,c
0000121C: 7F           ld    a,a
0000121D: 8C           adc   a,h
0000121E: 93           sub   e
0000121F: 7F           ld    a,a
00001220: 77           ld    (hl),a
00001221: 7E           ld    a,(hl)
00001222: 6B           ld    l,e
00001223: 5E           ld    e,(hl)
00001224: 7A           ld    a,d
00001225: 82           add   a,d
00001226: 80           add   a,b
00001227: 92           sub   d
00001228: 95           sub   l
00001229: 76           halt
0000122A: 75           ld    (hl),l
0000122B: 7A           ld    a,d
0000122C: 5B           ld    e,e
0000122D: 5B           ld    e,e
0000122E: 83           add   a,e
0000122F: 88           adc   a,b
00001230: 87           add   a,a
00001231: 9B           sbc   a,e
00001232: 93           sub   e
00001233: 71           ld    (hl),c
00001234: 74           ld    (hl),h
00001235: 70           ld    (hl),b
00001236: 54           ld    d,h
00001237: 69           ld    l,c
00001238: 8E           adc   a,(hl)
00001239: 8E           adc   a,(hl)
0000123A: 90           sub   b
0000123B: 9D           sbc   a,l
0000123C: 86           add   a,(hl)
0000123D: 6B           ld    l,e
0000123E: 6D           ld    l,l
0000123F: 58           ld    e,b
00001240: 55           ld    d,l
00001241: 7D           ld    a,l
00001242: 99           sbc   a,c
00001243: 96           sub   (hl)
00001244: 9B           sbc   a,e
00001245: 95           sub   l
00001246: 77           ld    (hl),a
00001247: 5E           ld    e,(hl)
00001248: 55           ld    d,l
00001249: 52           ld    d,d
0000124A: 70           ld    (hl),b
0000124B: 90           sub   b
0000124C: A3           and   e
0000124D: A1           and   c
0000124E: 97           sub   a
0000124F: 80           add   a,b
00001250: 5F           ld    e,a
00001251: 4C           ld    c,h
00001252: 4E           ld    c,(hl)
00001253: 6C           ld    l,h
00001254: 8B           adc   a,e
00001255: A4           and   h
00001256: AF           xor   a
00001257: A0           and   b
00001258: 7E           ld    a,(hl)
00001259: 5D           ld    e,l
0000125A: 46           ld    b,(hl)
0000125B: 43           ld    b,e
0000125C: 69           ld    l,c
0000125D: 92           sub   d
0000125E: AD           xor   l
0000125F: B6           or    (hl)
00001260: A6           and   (hl)
00001261: 7B           ld    a,e
00001262: 50           ld    d,b
00001263: 3A 43 69     ld    a,(6943h)
00001266: 9B           sbc   a,e
00001267: BD           cp    l
00001268: BD           cp    l
00001269: A5           and   l
0000126A: 72           ld    (hl),d
0000126B: 41           ld    b,c
0000126C: 2C           inc   l
0000126D: 40           ld    b,b
0000126E: 74           ld    (hl),h
0000126F: A9           xor   c
00001270: C6 C1        add   a,0C1h
00001272: 9E           sbc   a,(hl)
00001273: 5E           ld    e,(hl)
00001274: 2F           cpl
00001275: 25           dec   h
00001276: 46           ld    b,(hl)
00001277: 87           add   a,a
00001278: C1           pop   bc
00001279: D7           rst   10h
0000127A: C2 8C 4A     jp    nz,4A8Ch
0000127D: 1E 24        ld    e,24h
0000127F: 5D           ld    e,l
00001280: 9E           sbc   a,(hl)
00001281: CC D6 BA     call  z,0BAD6h
00001284: 70           ld    (hl),b
00001285: 29           add   hl,hl
00001286: 16 35        ld    d,35h
00001288: 78           ld    a,b
00001289: C4 E3 CF     call  nz,0CFE3h
0000128C: 95           sub   l
0000128D: 48           ld    c,b
0000128E: 15           dec   d
0000128F: 19           add   hl,de
00001290: 4E           ld    c,(hl)
00001291: 9B           sbc   a,e
00001292: D7           rst   10h
00001293: E3           ex    (sp),hl
00001294: C1           pop   bc
00001295: 70           ld    (hl),b
00001296: 23           inc   hl
00001297: 0F           rrca
00001298: 2D           dec   l
00001299: 74           ld    (hl),h
0000129A: C9           ret
0000129B: F1           pop   af
0000129C: D9           exx
0000129D: 97           sub   a
0000129E: 3D           dec   a
0000129F: 09           add   hl,bc
000012A0: 16 50        ld    d,50h
000012A2: B1           or    c
000012A3: ED E6        nop
000012A5: B5           or    l
000012A6: 56           ld    d,(hl)
000012A7: 0E 0B        ld    c,0Bh
000012A9: 3D           dec   a
000012AA: 8E           adc   a,(hl)
000012AB: D9           exx
000012AC: F1           pop   af
000012AD: CE 7C        adc   a,7Ch
000012AF: 23           inc   hl
000012B0: 0C           inc   c
000012B1: 29           add   hl,hl
000012B2: 6F           ld    l,a
000012B3: CB F7        set   6,a
000012B5: D6 83        sub   83h
000012B7: 33           inc   sp
000012B8: 14           inc   d
000012B9: 27           daa
000012BA: 61           ld    h,c
000012BB: C2 F2 CC     jp    nz,0CCF2h
000012BE: 7F           ld    a,a
000012BF: 3F           ccf
000012C0: 1F           rra
000012C1: 2E 6C        ld    l,6Ch
000012C3: C3 E3 B0     jp    0B0E3h
000012C6: 67           ld    h,a
000012C7: 3D           dec   a
000012C8: 2F           cpl
000012C9: 45           ld    b,l
000012CA: 89           adc   a,c
000012CB: D0           ret   nc
000012CC: D2 92 54     jp    nc,5492h
000012CF: 39           add   hl,sp
000012D0: 36 57        ld    (hl),57h
000012D2: A7           and   a
000012D3: DD CB 88 4C  bit   1,h
000012D7: 25           dec   h
000012D8: 23           inc   hl
000012D9: 63           ld    h,e
000012DA: C2 E9 CE     jp    nz,0CEE9h
000012DD: 8E           adc   a,(hl)
000012DE: 40           ld    b,b
000012DF: 0A           ld    a,(bc)
000012E0: 14           inc   d
000012E1: 57           ld    d,a
000012E2: B8           cp    b
000012E3: EB           ex    de,hl
000012E4: E1           pop   hl
000012E5: A4           and   h
000012E6: 45           ld    b,l
000012E7: 10 17        djnz  17h
000012E9: 47           ld    b,a
000012EA: A5           and   l
000012EB: F4 F0 AF     call  p,0AFF0h
000012EE: 5C           ld    e,h
000012EF: 22 17 3F     ld    (3F17h),hl
000012F2: 95           sub   l
000012F3: E7           rst   20h
000012F4: DC 99 5D     call  c,5D99h
000012F7: 34           inc   (hl)
000012F8: 2B           dec   hl
000012F9: 5A           ld    e,d
000012FA: BB           cp    e
000012FB: CF           rst   8
000012FC: 81           add   a,c
000012FD: 4C           ld    c,h
000012FE: 54           ld    d,h
000012FF: 5B           ld    e,e
00001300: 82           add   a,d
00001301: CC DA 88     call  z,88DAh
00001304: 21 11 39     ld    hl,3911h
00001307: 7A           ld    a,d
00001308: D7           rst   10h
00001309: FF           rst   38h
0000130A: DE 80        sbc   a,80h
0000130C: 20 00        jr    nz,130Eh
0000130E: 14           inc   d
0000130F: 5A           ld    e,d
00001310: D1           pop   de
00001311: FF           rst   38h
00001312: E0           ret   po
00001313: A5           and   l
00001314: 4B           ld    c,e
00001315: 03           inc   bc
00001316: 00           nop
00001317: 1F           rra
00001318: 73           ld    (hl),e
00001319: DB F9        in    0F9h
0000131B: D8           ret   c
0000131C: A5           and   l
0000131D: 4D           ld    c,l
0000131E: 0C           inc   c
0000131F: 0F           rrca
00001320: 31 73 D1     ld    sp,0D173h
00001323: FB           ei
00001324: E2 B1 61     jp    po,61B1h
00001327: 1E 0F        ld    e,0Fh
00001329: 27           daa
0000132A: 67           ld    h,a
0000132B: C0           ret   nz
0000132C: EF           rst   28h
0000132D: E7           rst   20h
0000132E: BE           cp    (hl)
0000132F: 67           ld    h,a
00001330: 1F           rra
00001331: 0D           dec   c
00001332: 1C           inc   e
00001333: 52           ld    d,d
00001334: BC           cp    h
00001335: FA EC BB     jp    m,0BBECh
00001338: 68           ld    l,b
00001339: 17           rla
0000133A: 03           inc   bc
0000133B: 1A           ld    a,(de)
0000133C: 56           ld    d,(hl)
0000133D: C1           pop   bc
0000133E: FD EB        ex    de,hl
00001340: B9           cp    c
00001341: 67           ld    h,a
00001342: 1B           dec   de
00001343: 0D           dec   c
00001344: 1F           rra
00001345: 54           ld    d,h
00001346: B7           or    a
00001347: F7           rst   30h
00001348: E7           rst   20h
00001349: BA           cp    d
0000134A: 77           ld    (hl),a
0000134B: 27           daa
0000134C: 11 1D 47     ld    de,471Dh
0000134F: 9C           sbc   a,h
00001350: EB           ex    de,hl
00001351: EC C5 8B     call  pe,8BC5h
00001354: 3C           inc   a
00001355: 1A           ld    a,(de)
00001356: 1A           ld    a,(de)
00001357: 38 89        jr    c,12E2h
00001359: DA E9 CB     jp    c,0CBE9h
0000135C: 9C           sbc   a,h
0000135D: 4E           ld    c,(hl)
0000135E: 1E 1A        ld    e,1Ah
00001360: 2D           dec   l
00001361: 65           ld    h,l
00001362: C6 E9        add   a,0E9h
00001364: D4 B5 73     call  nc,73B5h
00001367: 31 1A 1C     ld    sp,1C1Ah
0000136A: 43           ld    b,e
0000136B: 99           sbc   a,c
0000136C: E5           push  hl
0000136D: EE CC        xor   0CCh
0000136F: 8A           adc   a,d
00001370: 3B           dec   sp
00001371: 17           rla
00001372: 15           dec   d
00001373: 34           inc   (hl)
00001374: 88           adc   a,b
00001375: E0           ret   po
00001376: F3           di
00001377: CF           rst   8
00001378: 97           sub   a
00001379: 47           ld    b,a
0000137A: 19           add   hl,de
0000137B: 18 31        jr    13AEh
0000137D: 70           ld    (hl),b
0000137E: CF           rst   8
0000137F: F0           ret   p
00001380: D1           pop   de
00001381: A1           and   c
00001382: 5E           ld    e,(hl)
00001383: 2E 29        ld    l,29h
00001385: 2D           dec   l
00001386: 50           ld    d,b
00001387: A0           and   b
00001388: DD D5        push  de
0000138A: B9           cp    c
0000138B: 91           sub   c
0000138C: 4E           ld    c,(hl)
0000138D: 28 26        jr    z,13B5h
0000138F: 36 69        ld    (hl),69h
00001391: BC           cp    h
00001392: E2 CF AB     jp    po,0ABCFh
00001395: 77           ld    (hl),a
00001396: 3F           ccf
00001397: 2A 25 41     ld    hl,(4125h)
0000139A: 8A           adc   a,d
0000139B: D4 DE C8     call  nc,0C8DEh
0000139E: 9C           sbc   a,h
0000139F: 57           ld    d,a
000013A0: 25           dec   h
000013A1: 1E 2A        ld    e,2Ah
000013A3: 5B           ld    e,e
000013A4: BB           cp    e
000013A5: E9           jp    hl
000013A6: D3 AD        out   0ADh
000013A8: 7A           ld    a,d
000013A9: 36 20        ld    (hl),20h
000013AB: 27           daa
000013AC: 42           ld    b,d
000013AD: 89           adc   a,c
000013AE: D5           push  de
000013AF: E2 C2 98     jp    po,98C2h
000013B2: 61           ld    h,c
000013B3: 32 2B 32     ld    (322Bh),a
000013B6: 57           ld    d,a
000013B7: A6           and   (hl)
000013B8: D9           exx
000013B9: CE AF        adc   a,0AFh
000013BB: 91           sub   c
000013BC: 59           ld    e,c
000013BD: 33           inc   sp
000013BE: 2F           cpl
000013BF: 37           scf
000013C0: 5F           ld    e,a
000013C1: AE           xor   (hl)
000013C2: D9           exx
000013C3: C9           ret
000013C4: AC           xor   h
000013C5: 86           add   a,(hl)
000013C6: 4D           ld    c,l
000013C7: 33           inc   sp
000013C8: 31 36 63     ld    sp,6336h
000013CB: B9           cp    c
000013CC: DE CD        sbc   a,0CDh
000013CE: B2           or    d
000013CF: 8A           adc   a,d
000013D0: 44           ld    b,h
000013D1: 23           inc   hl
000013D2: 27           daa
000013D3: 3A 74 CC     ld    a,(0CC74h)
000013D6: E9           jp    hl
000013D7: C5           push  bc
000013D8: 9D           sbc   a,l
000013D9: 71           ld    (hl),c
000013DA: 38 26        jr    c,1402h
000013DC: 31 48 89     ld    sp,8948h
000013DF: CE D9        adc   a,0D9h
000013E1: BA           cp    d
000013E2: 97           sub   a
000013E3: 6D           ld    l,l
000013E4: 40           ld    b,b
000013E5: 37           scf
000013E6: 3D           dec   a
000013E7: 49           ld    c,c
000013E8: 89           adc   a,c
000013E9: CD D1 B3     call  0B3D1h
000013EC: 97           sub   a
000013ED: 73           ld    (hl),e
000013EE: 45           ld    b,l
000013EF: 41           ld    b,c
000013F0: 43           ld    b,e
000013F1: 40           ld    b,b
000013F2: 6F           ld    l,a
000013F3: BD           cp    l
000013F4: D4 B4 9A     call  nc,9AB4h
000013F7: 7C           ld    a,h
000013F8: 4C           ld    c,h
000013F9: 43           ld    b,e
000013FA: 49           ld    c,c
000013FB: 40           ld    b,b
000013FC: 5A           ld    e,d
000013FD: AC           xor   h
000013FE: D4 BE A0     call  nc,0A0BEh
00001401: 88           adc   a,b
00001402: 5A           ld    e,d
00001403: 41           ld    b,c
00001404: 46           ld    b,(hl)
00001405: 3E 4F        ld    a,4Fh
00001407: 9B           sbc   a,e
00001408: DA CB 9C     jp    c,9CCBh
0000140B: 87           add   a,a
0000140C: 68           ld    l,b
0000140D: 48           ld    c,b
0000140E: 48           ld    c,b
0000140F: 45           ld    b,l
00001410: 45           ld    b,l
00001411: 7C           ld    a,h
00001412: C8           ret   z
00001413: D2 A6 8D     jp    nc,8DA6h
00001416: 7B           ld    a,e
00001417: 56           ld    d,(hl)
00001418: 4E           ld    c,(hl)
00001419: 50           ld    d,b
0000141A: 43           ld    b,e
0000141B: 58           ld    e,b
0000141C: A9           xor   c
0000141D: D3 B5        out   0B5h
0000141F: 92           sub   d
00001420: 86           add   a,(hl)
00001421: 60           ld    h,b
00001422: 49           ld    c,c
00001423: 55           ld    d,l
00001424: 4C           ld    c,h
00001425: 44           ld    b,h
00001426: 80           add   a,b
00001427: CE C9        adc   a,0C9h
00001429: 99           sbc   a,c
0000142A: 8F           adc   a,a
0000142B: 7F           ld    a,a
0000142C: 52           ld    d,d
0000142D: 4D           ld    c,l
0000142E: 5D           ld    e,l
0000142F: 4A           ld    c,d
00001430: 4E           ld    c,(hl)
00001431: 9B           sbc   a,e
00001432: D4 B6 8D     call  nc,8DB6h
00001435: 8E           adc   a,(hl)
00001436: 73           ld    (hl),e
00001437: 4A           ld    c,d
00001438: 58           ld    e,b
00001439: 61           ld    h,c
0000143A: 47           ld    b,a
0000143B: 58           ld    e,b
0000143C: B1           or    c
0000143D: D2 9F 87     jp    nc,879Fh
00001440: 89           adc   a,c
00001441: 63           ld    h,e
00001442: 4E           ld    c,(hl)
00001443: 69           ld    l,c
00001444: 65           ld    h,l
00001445: 42           ld    b,d
00001446: 63           ld    h,e
00001447: BB           cp    e
00001448: C4 8F 88     call  nz,888Fh
0000144B: 8B           adc   a,e
0000144C: 62           ld    h,d
0000144D: 56           ld    d,(hl)
0000144E: 76           halt
0000144F: 64           ld    h,h
00001450: 3D           dec   a
00001451: 60           ld    h,b
00001452: B5           or    l
00001453: B9           cp    c
00001454: 8F           adc   a,a
00001455: 8F           adc   a,a
00001456: 91           sub   c
00001457: 67           ld    h,a
00001458: 5D           ld    e,l
00001459: 80           add   a,b
0000145A: 80           add   a,b
0000145B: FF           rst   38h
0000145C: 80           add   a,b
0000145D: 80           add   a,b
0000145E: 80           add   a,b
0000145F: 80           add   a,b
00001460: 80           add   a,b
00001461: 80           add   a,b
00001462: 80           add   a,b
00001463: 80           add   a,b
00001464: 80           add   a,b
00001465: 80           add   a,b
00001466: 80           add   a,b
00001467: 80           add   a,b
00001468: 80           add   a,b
00001469: 80           add   a,b
0000146A: 80           add   a,b
0000146B: 80           add   a,b
0000146C: 80           add   a,b
0000146D: 80           add   a,b
0000146E: 80           add   a,b
0000146F: 80           add   a,b
00001470: 80           add   a,b
00001471: 80           add   a,b
00001472: 80           add   a,b
00001473: 80           add   a,b
00001474: 80           add   a,b
00001475: 80           add   a,b
00001476: 80           add   a,b
00001477: 80           add   a,b
00001478: 80           add   a,b
00001479: 80           add   a,b
0000147A: 80           add   a,b
0000147B: 00           nop
0000147C: 10 10        djnz  10h
0000147E: 20 00        jr    nz,1480h
00001480: 20 20        jr    nz,14A2h
00001482: 40           ld    b,b
00001483: 60           ld    h,b
00001484: 50           ld    d,b
00001485: 70           ld    (hl),b
00001486: 50           ld    d,b
00001487: 50           ld    d,b
00001488: 10 40        djnz  40h
0000148A: 70           ld    (hl),b
0000148B: 70           ld    (hl),b
0000148C: 60           ld    h,b
0000148D: 40           ld    b,b
0000148E: 40           ld    b,b
0000148F: 40           ld    b,b
00001490: 70           ld    (hl),b
00001491: 60           ld    h,b
00001492: 40           ld    b,b
00001493: 40           ld    b,b
00001494: 70           ld    (hl),b
00001495: 40           ld    b,b
00001496: 60           ld    h,b
00001497: 70           ld    (hl),b
00001498: 30 50        jr    nc,14EAh
0000149A: 70           ld    (hl),b
0000149B: 70           ld    (hl),b
0000149C: 70           ld    (hl),b
0000149D: 68           ld    l,b
0000149E: 80           add   a,b
0000149F: 80           add   a,b
000014A0: 80           add   a,b
000014A1: 80           add   a,b
000014A2: 80           add   a,b
000014A3: 80           add   a,b
000014A4: 80           add   a,b
000014A5: 80           add   a,b
000014A6: 80           add   a,b
000014A7: 80           add   a,b
000014A8: 80           add   a,b
000014A9: 80           add   a,b
000014AA: 80           add   a,b
000014AB: 80           add   a,b
000014AC: 80           add   a,b
000014AD: 80           add   a,b
000014AE: 80           add   a,b
000014AF: 80           add   a,b
000014B0: 80           add   a,b
000014B1: 80           add   a,b
000014B2: 80           add   a,b
000014B3: 80           add   a,b
000014B4: 80           add   a,b
000014B5: 80           add   a,b
000014B6: 80           add   a,b
000014B7: 80           add   a,b
000014B8: 80           add   a,b
000014B9: 80           add   a,b
000014BA: 80           add   a,b
000014BB: 80           add   a,b
000014BC: 80           add   a,b
000014BD: 80           add   a,b
000014BE: 80           add   a,b
000014BF: 80           add   a,b
000014C0: 00           nop
000014C1: 00           nop
000014C2: 03           inc   bc
000014C3: 00           nop
000014C4: 00           nop
000014C5: 00           nop
000014C6: 03           inc   bc
000014C7: 03           inc   bc
000014C8: 05           dec   b
000014C9: 00           nop
000014CA: 00           nop
000014CB: 00           nop
000014CC: 00           nop
000014CD: 03           inc   bc
000014CE: 00           nop
000014CF: D5           push  de
000014D0: 15           dec   d
000014D1: 84           add   a,h
000014D2: 15           dec   d
000014D3: 44           ld    b,h
000014D4: 16 99        ld    d,99h
000014D6: 15           dec   d
000014D7: 46           ld    b,(hl)
000014D8: 15           dec   d
000014D9: 46           ld    b,(hl)
000014DA: 15           dec   d
000014DB: 46           ld    b,(hl)
000014DC: 15           dec   d
000014DD: 46           ld    b,(hl)
000014DE: 15           dec   d
000014DF: 46           ld    b,(hl)
000014E0: 15           dec   d
000014E1: 46           ld    b,(hl)
000014E2: 15           dec   d
000014E3: 46           ld    b,(hl)
000014E4: 15           dec   d
000014E5: 46           ld    b,(hl)
000014E6: 15           dec   d
000014E7: 46           ld    b,(hl)
000014E8: 15           dec   d
000014E9: 46           ld    b,(hl)
000014EA: 15           dec   d
000014EB: 46           ld    b,(hl)
000014EC: 15           dec   d
000014ED: 46           ld    b,(hl)
000014EE: 15           dec   d
000014EF: 46           ld    b,(hl)
000014F0: 15           dec   d
000014F1: 84           add   a,h
000014F2: 15           dec   d
000014F3: 99           sbc   a,c
000014F4: 15           dec   d
000014F5: AF           xor   a
000014F6: 15           dec   d
000014F7: D5           push  de
000014F8: 15           dec   d
000014F9: EC 15 0E     call  pe,0E15h
000014FC: 16 23        ld    d,23h
000014FE: 16 44        ld    d,44h
00001500: 16 7B        ld    d,7Bh
00001502: 16 9A        ld    d,9Ah
00001504: 16 B2        ld    d,0B2h
00001506: 16 CE        ld    d,0CEh
00001508: 16 FD        ld    d,0FDh
0000150A: 16 18        ld    d,18h
0000150C: 17           rla
0000150D: 44           ld    b,h
0000150E: 17           rla
0000150F: 5C           ld    e,h
00001510: 17           rla
00001511: 76           halt
00001512: 17           rla
00001513: 8B           adc   a,e
00001514: 17           rla
00001515: A9           xor   c
00001516: 17           rla
00001517: D7           rst   10h
00001518: 17           rla
00001519: 0C           inc   c
0000151A: 18 5B        jr    1577h
0000151C: 18 78        jr    1596h
0000151E: 18 9A        jr    14BAh
00001520: 18 CF        jr    14F1h
00001522: 18 F5        jr    1519h
00001524: 18 0C        jr    1532h
00001526: 19           add   hl,de
00001527: 2D           dec   l
00001528: 19           add   hl,de
00001529: 57           ld    d,a
0000152A: 19           add   hl,de
0000152B: 0C           inc   c
0000152C: 1A           ld    a,(de)
0000152D: 49           ld    c,c
0000152E: 1A           ld    a,(de)
0000152F: 6F           ld    l,a
00001530: 1A           ld    a,(de)
00001531: B6           or    (hl)
00001532: 1A           ld    a,(de)
00001533: EA 1A 2E     jp    pe,2E1Ah
00001536: 1B           dec   de
00001537: C8           ret   z
00001538: 1B           dec   de
00001539: 1B           dec   de
0000153A: 1C           inc   e
0000153B: 9D           sbc   a,l
0000153C: 1C           inc   e
0000153D: B4           or    h
0000153E: 01 B4 11     ld    bc,11B4h
00001541: C1           pop   bc
00001542: 0C           inc   c
00001543: F4 0C FF     call  p,0FF0Ch
00001546: 03           inc   bc
00001547: 80           add   a,b
00001548: 02           ld    (bc),a
00001549: 01 62 15     ld    bc,1562h
0000154C: 00           nop
0000154D: 00           nop
0000154E: 00           nop
0000154F: 00           nop
00001550: 80           add   a,b
00001551: 05           dec   b
00001552: 01 6F 15     ld    bc,156Fh
00001555: 00           nop
00001556: 00           nop
00001557: 00           nop
00001558: 00           nop
00001559: 80           add   a,b
0000155A: 06 01        ld    b,1
0000155C: 79           ld    a,c
0000155D: 15           dec   d
0000155E: 00           nop
0000155F: 00           nop
00001560: 00           nop
00001561: 00           nop
00001562: FE 00        cp    0
00001564: 00           nop
00001565: 00           nop
00001566: 00           nop
00001567: EF           rst   28h
00001568: 33           inc   sp
00001569: F8           ret   m
0000156A: AC           xor   h
0000156B: 1A           ld    a,(de)
0000156C: 80           add   a,b
0000156D: 12           ld    (de),a
0000156E: F2 EF 33     jp    p,33EFh
00001571: 80           add   a,b
00001572: 04           inc   b
00001573: F8           ret   m
00001574: AC           xor   h
00001575: 1A           ld    a,(de)
00001576: 80           add   a,b
00001577: 0A           ld    a,(bc)
00001578: F2 EF 33     jp    p,33EFh
0000157B: 80           add   a,b
0000157C: 08           ex    af,af'
0000157D: F8           ret   m
0000157E: AC           xor   h
0000157F: 1A           ld    a,(de)
00001580: E5           push  hl
00001581: 80           add   a,b
00001582: 02           ld    (bc),a
00001583: F2 01 A0     jp    p,0A001h
00001586: 06 01        ld    b,1
00001588: 8E           adc   a,(hl)
00001589: 15           dec   d
0000158A: 00           nop
0000158B: 00           nop
0000158C: 00           nop
0000158D: 00           nop
0000158E: EF           rst   28h
0000158F: 01 81 F1     ld    bc,0F181h
00001592: 0A           ld    a,(bc)
00001593: 08           ex    af,af'
00001594: 80           add   a,b
00001595: 00           nop
00001596: 00           nop
00001597: 20 F2        jr    nz,158Bh
00001599: 02           ld    (bc),a
0000159A: 80           add   a,b
0000159B: 05           dec   b
0000159C: 01 AC 15     ld    bc,15ACh
0000159F: 00           nop
000015A0: 00           nop
000015A1: 00           nop
000015A2: 00           nop
000015A3: 80           add   a,b
000015A4: 06 01        ld    b,1
000015A6: AC           xor   h
000015A7: 15           dec   d
000015A8: 00           nop
000015A9: 00           nop
000015AA: 00           nop
000015AB: 00           nop
000015AC: EF           rst   28h
000015AD: 0D           dec   c
000015AE: F2 03 80     jp    p,8003h
000015B1: 02           ld    (bc),a
000015B2: 01 CB 15     ld    bc,15CBh
000015B5: 00           nop
000015B6: 00           nop
000015B7: 00           nop
000015B8: 00           nop
000015B9: 80           add   a,b
000015BA: 05           dec   b
000015BB: 01 D0 15     ld    bc,15D0h
000015BE: 00           nop
000015BF: 00           nop
000015C0: 00           nop
000015C1: 00           nop
000015C2: 80           add   a,b
000015C3: 06 01        ld    b,1
000015C5: D0           ret   nc
000015C6: 15           dec   d
000015C7: 00           nop
000015C8: 00           nop
000015C9: 00           nop
000015CA: 00           nop
000015CB: FE 00        cp    0
000015CD: 00           nop
000015CE: 00           nop
000015CF: 00           nop
000015D0: EF           rst   28h
000015D1: 00           nop
000015D2: 80           add   a,b
000015D3: 0A           ld    a,(bc)
000015D4: F2 01 A0     jp    p,0A001h
000015D7: 06 01        ld    b,1
000015D9: DF           rst   18h
000015DA: 15           dec   d
000015DB: 00           nop
000015DC: 00           nop
000015DD: 00           nop
000015DE: 00           nop
000015DF: EF           rst   28h
000015E0: 01 81 F1     ld    bc,0F181h
000015E3: 0A           ld    a,(bc)
000015E4: 08           ex    af,af'
000015E5: 80           add   a,b
000015E6: 00           nop
000015E7: 00           nop
000015E8: 20 F6        jr    nz,15E0h
000015EA: E1           pop   hl
000015EB: 15           dec   d
000015EC: 02           ld    (bc),a
000015ED: 80           add   a,b
000015EE: 05           dec   b
000015EF: 01 FF 15     ld    bc,15FFh
000015F2: 04           inc   b
000015F3: 00           nop
000015F4: 00           nop
000015F5: 00           nop
000015F6: 80           add   a,b
000015F7: 06 01        ld    b,1
000015F9: FF           rst   38h
000015FA: 15           dec   d
000015FB: 05           dec   b
000015FC: 00           nop
000015FD: 00           nop
000015FE: 00           nop
000015FF: EF           rst   28h
00001600: 03           inc   bc
00001601: A4           and   h
00001602: 01 88 02     ld    bc,288h
00001605: EE 01        xor   1
00001607: 8E           adc   a,(hl)
00001608: 03           inc   bc
00001609: EE 00        xor   0
0000160B: 80           add   a,b
0000160C: 08           ex    af,af'
0000160D: F2 01 A0     jp    p,0A001h
00001610: 06 01        ld    b,1
00001612: 18 16        jr    162Ah
00001614: 00           nop
00001615: 00           nop
00001616: 00           nop
00001617: 00           nop
00001618: EF           rst   28h
00001619: 02           ld    (bc),a
0000161A: A8           xor   b
0000161B: 96           sub   (hl)
0000161C: 8E           adc   a,(hl)
0000161D: 06 80        ld    b,80h
0000161F: 00           nop
00001620: 00           nop
00001621: 08           ex    af,af'
00001622: F2 01 A0     jp    p,0A001h
00001625: 06 01        ld    b,1
00001627: 2D           dec   l
00001628: 16 10        ld    d,10h
0000162A: 00           nop
0000162B: 00           nop
0000162C: 00           nop
0000162D: EF           rst   28h
0000162E: 0C           inc   c
0000162F: 88           adc   a,b
00001630: C7           rst   0
00001631: 53           ld    d,e
00001632: 02           ld    (bc),a
00001633: EE 01        xor   1
00001635: A7           and   a
00001636: 3D           dec   a
00001637: 57           ld    d,a
00001638: 02           ld    (bc),a
00001639: 90           sub   b
0000163A: AE           xor   (hl)
0000163B: 97           sub   a
0000163C: 01 EE 00     ld    bc,0EEh
0000163F: 80           add   a,b
00001640: 00           nop
00001641: 00           nop
00001642: 08           ex    af,af'
00001643: F2 02 A0     jp    p,0A002h
00001646: 05           dec   b
00001647: 01 57 16     ld    bc,1657h
0000164A: 00           nop
0000164B: 00           nop
0000164C: 00           nop
0000164D: 00           nop
0000164E: A0           and   b
0000164F: 06 01        ld    b,1
00001651: 6E           ld    l,(hl)
00001652: 16 00        ld    d,0
00001654: 00           nop
00001655: 00           nop
00001656: 00           nop
00001657: EF           rst   28h
00001658: 0D           dec   c
00001659: 90           sub   b
0000165A: F7           rst   30h
0000165B: 21 20 EE     ld    hl,0EE20h
0000165E: 01 A4 00     ld    bc,0A4h
00001661: FE 18        cp    18h
00001663: A3           and   e
00001664: 00           nop
00001665: FD 14        inc   d
00001667: A2           and   d
00001668: 00           nop
00001669: 01 30 F6     ld    bc,0F630h
0000166C: 5D           ld    e,l
0000166D: 16 EF        ld    d,0EFh
0000166F: 0D           dec   c
00001670: 80           add   a,b
00001671: 00           nop
00001672: 00           nop
00001673: 08           ex    af,af'
00001674: 90           sub   b
00001675: F7           rst   30h
00001676: 21 20 F6     ld    hl,0F620h
00001679: 5D           ld    e,l
0000167A: 16 01        ld    d,1
0000167C: A0           and   b
0000167D: 06 01        ld    b,1
0000167F: 85           add   a,l
00001680: 16 00        ld    d,0
00001682: 00           nop
00001683: 00           nop
00001684: 00           nop
00001685: EF           rst   28h
00001686: 0F           rrca
00001687: 94           sub   h
00001688: 00           nop
00001689: 00           nop
0000168A: 02           ld    (bc),a
0000168B: 87           add   a,a
0000168C: 9F           sbc   a,a
0000168D: 9F           sbc   a,a
0000168E: 04           inc   b
0000168F: EE 01        xor   1
00001691: 90           sub   b
00001692: 54           ld    d,h
00001693: 72           ld    (hl),d
00001694: 04           inc   b
00001695: 80           add   a,b
00001696: 00           nop
00001697: 00           nop
00001698: 20 F2        jr    nz,168Ch
0000169A: 01 80 06     ld    bc,680h
0000169D: 01 A4 16     ld    bc,16A4h
000016A0: 00           nop
000016A1: 00           nop
000016A2: 00           nop
000016A3: 00           nop
000016A4: EF           rst   28h
000016A5: 10 81        djnz  81h
000016A7: 01 EE 01     ld    bc,1EEh
000016AA: 90           sub   b
000016AB: A0           and   b
000016AC: B0           or    b
000016AD: EE 00        xor   0
000016AF: 80           add   a,b
000016B0: 10 F2        djnz  0F2h
000016B2: 01 80 02     ld    bc,280h
000016B5: 01 BC 16     ld    bc,16BCh
000016B8: 00           nop
000016B9: 00           nop
000016BA: 00           nop
000016BB: 00           nop
000016BC: FE 03        cp    3
000016BE: 03           inc   bc
000016BF: 00           nop
000016C0: 00           nop
000016C1: EF           rst   28h
000016C2: 11 9C 02     ld    de,29Ch
000016C5: 81           add   a,c
000016C6: 02           ld    (bc),a
000016C7: 80           add   a,b
000016C8: 01 9C 04     ld    bc,49Ch
000016CB: 80           add   a,b
000016CC: 20 F2        jr    nz,16C0h
000016CE: 01 A0 02     ld    bc,2A0h
000016D1: 01 D8 16     ld    bc,16D8h
000016D4: 00           nop
000016D5: 00           nop
000016D6: 00           nop
000016D7: 00           nop
000016D8: FE 03        cp    3
000016DA: 03           inc   bc
000016DB: 00           nop
000016DC: 00           nop
000016DD: EF           rst   28h
000016DE: 09           add   hl,bc
000016DF: A0           and   b
000016E0: 00           nop
000016E1: 00           nop
000016E2: 04           inc   b
000016E3: EE 01        xor   1
000016E5: A0           and   b
000016E6: E7           rst   20h
000016E7: AD           xor   l
000016E8: 03           inc   bc
000016E9: A6           and   (hl)
000016EA: 28 DD        jr    z,16C9h
000016EC: 02           ld    (bc),a
000016ED: FB           ei
000016EE: 01 F7 00     ld    bc,0F7h
000016F1: 10 E5        djnz  0E5h
000016F3: 16 FB        ld    d,0FBh
000016F5: F0           ret   p
000016F6: EE 00        xor   0
000016F8: 80           add   a,b
000016F9: 00           nop
000016FA: 00           nop
000016FB: 40           ld    b,b
000016FC: F2 01 80     jp    p,8001h
000016FF: 02           ld    (bc),a
00001700: 01 07 17     ld    bc,1707h
00001703: 00           nop
00001704: 00           nop
00001705: 00           nop
00001706: 00           nop
00001707: FE 03        cp    3
00001709: 03           inc   bc
0000170A: 00           nop
0000170B: 00           nop
0000170C: EF           rst   28h
0000170D: 13           inc   de
0000170E: B0           or    b
0000170F: 04           inc   b
00001710: F7           rst   30h
00001711: 00           nop
00001712: 0F           rrca
00001713: 0E 17        ld    c,17h
00001715: 80           add   a,b
00001716: 40           ld    b,b
00001717: F2 03 A0     jp    p,0A003h
0000171A: 02           ld    (bc),a
0000171B: 01 34 17     ld    bc,1734h
0000171E: 00           nop
0000171F: 00           nop
00001720: 00           nop
00001721: 00           nop
00001722: A0           and   b
00001723: 05           dec   b
00001724: 01 39 17     ld    bc,1739h
00001727: 00           nop
00001728: 00           nop
00001729: 00           nop
0000172A: 00           nop
0000172B: A0           and   b
0000172C: 05           dec   b
0000172D: 01 39 17     ld    bc,1739h
00001730: 00           nop
00001731: 00           nop
00001732: 00           nop
00001733: 00           nop
00001734: FE 03        cp    3
00001736: 03           inc   bc
00001737: 00           nop
00001738: 00           nop
00001739: EF           rst   28h
0000173A: 15           dec   d
0000173B: 84           add   a,h
0000173C: 01 00 30     ld    bc,3000h
0000173F: 80           add   a,b
00001740: 00           nop
00001741: 00           nop
00001742: 40           ld    b,b
00001743: F2 01 80     jp    p,8001h
00001746: 02           ld    (bc),a
00001747: 01 4E 17     ld    bc,174Eh
0000174A: F8           ret   m
0000174B: 00           nop
0000174C: 00           nop
0000174D: 00           nop
0000174E: FE 00        cp    0
00001750: 03           inc   bc
00001751: 03           inc   bc
00001752: 00           nop
00001753: EF           rst   28h
00001754: 16 98        ld    d,98h
00001756: 01 8C 01     ld    bc,18Ch
00001759: 90           sub   b
0000175A: 04           inc   b
0000175B: F2 01 A0     jp    p,0A001h
0000175E: 02           ld    (bc),a
0000175F: 01 66 17     ld    bc,1766h
00001762: 00           nop
00001763: 00           nop
00001764: 00           nop
00001765: 00           nop
00001766: FE 00        cp    0
00001768: 00           nop
00001769: 03           inc   bc
0000176A: 00           nop
0000176B: EF           rst   28h
0000176C: 17           rla
0000176D: 82           add   a,d
0000176E: CB A3        res   4,e
00001770: 04           inc   b
00001771: 80           add   a,b
00001772: 00           nop
00001773: 00           nop
00001774: 40           ld    b,b
00001775: F2 01 80     jp    p,8001h
00001778: 06 01        ld    b,1
0000177A: 80           add   a,b
0000177B: 17           rla
0000177C: 00           nop
0000177D: 00           nop
0000177E: 00           nop
0000177F: 00           nop
00001780: EF           rst   28h
00001781: 1A           ld    a,(de)
00001782: 81           add   a,c
00001783: 03           inc   bc
00001784: 83           add   a,e
00001785: 04           inc   b
00001786: 81           add   a,c
00001787: 03           inc   bc
00001788: 80           add   a,b
00001789: 10 F2        djnz  0F2h
0000178B: 01 A0 02     ld    bc,2A0h
0000178E: 01 95 17     ld    bc,1795h
00001791: 00           nop
00001792: 00           nop
00001793: 00           nop
00001794: 00           nop
00001795: FE 00        cp    0
00001797: 03           inc   bc
00001798: 03           inc   bc
00001799: 00           nop
0000179A: EF           rst   28h
0000179B: 1D           dec   e
0000179C: A2           and   d
0000179D: EC 96 04     call  pe,496h
000017A0: AB           xor   e
000017A1: E9           jp    hl
000017A2: BF           cp    a
000017A3: 04           inc   b
000017A4: 80           add   a,b
000017A5: 00           nop
000017A6: 00           nop
000017A7: 40           ld    b,b
000017A8: F2 03 80     jp    p,8003h
000017AB: 02           ld    (bc),a
000017AC: 01 C5 17     ld    bc,17C5h
000017AF: 00           nop
000017B0: 00           nop
000017B1: 00           nop
000017B2: 00           nop
000017B3: 80           add   a,b
000017B4: 05           dec   b
000017B5: 01 CA 17     ld    bc,17CAh
000017B8: 00           nop
000017B9: 00           nop
000017BA: 00           nop
000017BB: 00           nop
000017BC: 80           add   a,b
000017BD: 06 01        ld    b,1
000017BF: CA 17 00     jp    z,17h
000017C2: 00           nop
000017C3: 00           nop
000017C4: 00           nop
000017C5: FE 00        cp    0
000017C7: 00           nop
000017C8: 00           nop
000017C9: 01 EF 06     ld    bc,6EFh
000017CC: B0           or    b
000017CD: 60           ld    h,b
000017CE: EE 01        xor   1
000017D0: 80           add   a,b
000017D1: 40           ld    b,b
000017D2: EE 00        xor   0
000017D4: 80           add   a,b
000017D5: 40           ld    b,b
000017D6: F2 03 A0     jp    p,0A003h
000017D9: 02           ld    (bc),a
000017DA: 01 F3 17     ld    bc,17F3h
000017DD: 00           nop
000017DE: 00           nop
000017DF: 00           nop
000017E0: 08           ex    af,af'
000017E1: A0           and   b
000017E2: 05           dec   b
000017E3: 01 F8 17     ld    bc,17F8h
000017E6: 00           nop
000017E7: 00           nop
000017E8: 00           nop
000017E9: 08           ex    af,af'
000017EA: A0           and   b
000017EB: 06 01        ld    b,1
000017ED: F8           ret   m
000017EE: 17           rla
000017EF: 00           nop
000017F0: 00           nop
000017F1: 00           nop
000017F2: 08           ex    af,af'
000017F3: FE 00        cp    0
000017F5: 00           nop
000017F6: 03           inc   bc
000017F7: 00           nop
000017F8: EF           rst   28h
000017F9: 21 81 F8     ld    hl,0F881h
000017FC: 05           dec   b
000017FD: 08           ex    af,af'
000017FE: EE 01        xor   1
00001800: F7           rst   30h
00001801: 00           nop
00001802: 20 FA        jr    nz,17FEh
00001804: 17           rla
00001805: EE 00        xor   0
00001807: 80           add   a,b
00001808: 00           nop
00001809: 00           nop
0000180A: 01 F2 02     ld    bc,2F2h
0000180D: A0           and   b
0000180E: 05           dec   b
0000180F: 01 1F 18     ld    bc,181Fh
00001812: 03           inc   bc
00001813: 00           nop
00001814: 00           nop
00001815: 00           nop
00001816: A0           and   b
00001817: 06 01        ld    b,1
00001819: 3A 18 09     ld    a,(918h)
0000181C: 00           nop
0000181D: 00           nop
0000181E: 00           nop
0000181F: EF           rst   28h
00001820: 29           add   hl,hl
00001821: 8D           adc   a,l
00001822: 00           nop
00001823: 00           nop
00001824: 03           inc   bc
00001825: 80           add   a,b
00001826: 00           nop
00001827: 00           nop
00001828: 01 8D 00     ld    bc,8Dh
0000182B: 00           nop
0000182C: 08           ex    af,af'
0000182D: EE 01        xor   1
0000182F: 8E           adc   a,(hl)
00001830: D6 66        sub   66h
00001832: 06 EE        ld    b,0EEh
00001834: 00           nop
00001835: 80           add   a,b
00001836: 00           nop
00001837: 00           nop
00001838: 20 F2        jr    nz,182Ch
0000183A: EF           rst   28h
0000183B: 2A 8E 00     ld    hl,(8Eh)
0000183E: 00           nop
0000183F: 03           inc   bc
00001840: 80           add   a,b
00001841: 00           nop
00001842: 00           nop
00001843: 01 EF 29     ld    bc,29EFh
00001846: 80           add   a,b
00001847: 00           nop
00001848: 00           nop
00001849: 04           inc   b
0000184A: 99           sbc   a,c
0000184B: 00           nop
0000184C: 00           nop
0000184D: 08           ex    af,af'
0000184E: EE 01        xor   1
00001850: 99           sbc   a,c
00001851: EF           rst   28h
00001852: 4E           ld    c,(hl)
00001853: 08           ex    af,af'
00001854: EE 00        xor   0
00001856: 80           add   a,b
00001857: 00           nop
00001858: 00           nop
00001859: 38 F2        jr    c,184Dh
0000185B: 01 A0 06     ld    bc,6A0h
0000185E: 01 65 18     ld    bc,1865h
00001861: 00           nop
00001862: 00           nop
00001863: 00           nop
00001864: 00           nop
00001865: EF           rst   28h
00001866: 27           daa
00001867: 9E           sbc   a,(hl)
00001868: 47           ld    b,a
00001869: 23           inc   hl
0000186A: 04           inc   b
0000186B: EE 01        xor   1
0000186D: 8E           adc   a,(hl)
0000186E: 00           nop
0000186F: 00           nop
00001870: 20 EE        jr    nz,1860h
00001872: 00           nop
00001873: 80           add   a,b
00001874: 00           nop
00001875: 00           nop
00001876: 08           ex    af,af'
00001877: F2 01 A0     jp    p,0A001h
0000187A: 06 01        ld    b,1
0000187C: 82           add   a,d
0000187D: 18 00        jr    187Fh
0000187F: 00           nop
00001880: 00           nop
00001881: 00           nop
00001882: EF           rst   28h
00001883: 22 8F B4     ld    (0B48Fh),hl
00001886: CD 04 EE     call  0EE04h
00001889: 01 9B 1F     ld    bc,1F9Bh
0000188C: 92           sub   d
0000188D: 04           inc   b
0000188E: F7           rst   30h
0000188F: 00           nop
00001890: 08           ex    af,af'
00001891: 84           add   a,h
00001892: 18 EE        jr    1882h
00001894: 00           nop
00001895: 80           add   a,b
00001896: 00           nop
00001897: 00           nop
00001898: 08           ex    af,af'
00001899: F2 03 A0     jp    p,0A003h
0000189C: 02           ld    (bc),a
0000189D: 01 B6 18     ld    bc,18B6h
000018A0: 00           nop
000018A1: 00           nop
000018A2: 00           nop
000018A3: 00           nop
000018A4: A0           and   b
000018A5: 05           dec   b
000018A6: 01 BB 18     ld    bc,18BBh
000018A9: 00           nop
000018AA: 00           nop
000018AB: 00           nop
000018AC: 00           nop
000018AD: A0           and   b
000018AE: 06 01        ld    b,1
000018B0: BB           cp    e
000018B1: 18 00        jr    18B3h
000018B3: 00           nop
000018B4: 00           nop
000018B5: 00           nop
000018B6: FE 00        cp    0
000018B8: 00           nop
000018B9: 03           inc   bc
000018BA: 00           nop
000018BB: EF           rst   28h
000018BC: 26 AB        ld    h,0ABh
000018BE: F8           ret   m
000018BF: 91           sub   c
000018C0: 08           ex    af,af'
000018C1: EE 01        xor   1
000018C3: F7           rst   30h
000018C4: 00           nop
000018C5: 08           ex    af,af'
000018C6: BD           cp    l
000018C7: 18 EE        jr    18B7h
000018C9: 00           nop
000018CA: 80           add   a,b
000018CB: 00           nop
000018CC: 00           nop
000018CD: 08           ex    af,af'
000018CE: F2 01 A0     jp    p,0A001h
000018D1: 02           ld    (bc),a
000018D2: 01 D9 18     ld    bc,18D9h
000018D5: 00           nop
000018D6: 00           nop
000018D7: 00           nop
000018D8: 00           nop
000018D9: FE 00        cp    0
000018DB: 00           nop
000018DC: 03           inc   bc
000018DD: 00           nop
000018DE: EF           rst   28h
000018DF: 28 C5        jr    z,18A6h
000018E1: 22 A1 02     ld    (2A1h),hl
000018E4: EE 01        xor   1
000018E6: B4           or    h
000018E7: F5           push  af
000018E8: 1F           rra
000018E9: 04           inc   b
000018EA: C5           push  bc
000018EB: 00           nop
000018EC: 00           nop
000018ED: 01 EE 00     ld    bc,0EEh
000018F0: 80           add   a,b
000018F1: 00           nop
000018F2: 00           nop
000018F3: 20 F2        jr    nz,18E7h
000018F5: 01 80 06     ld    bc,680h
000018F8: 01 FF 18     ld    bc,18FFh
000018FB: 00           nop
000018FC: 00           nop
000018FD: 00           nop
000018FE: 00           nop
000018FF: EF           rst   28h
00001900: 2B           dec   hl
00001901: 94           sub   h
00001902: 04           inc   b
00001903: 80           add   a,b
00001904: 01 90 01     ld    bc,190h
00001907: 98           sbc   a,b
00001908: 01 80 04     ld    bc,480h
0000190B: F2 01 A0     jp    p,0A001h
0000190E: 06 01        ld    b,1
00001910: 16 19        ld    d,19h
00001912: 00           nop
00001913: 00           nop
00001914: 00           nop
00001915: 00           nop
00001916: EF           rst   28h
00001917: 2C           inc   l
00001918: C1           pop   bc
00001919: DB 2D        in    2Dh
0000191B: 04           inc   b
0000191C: EE 01        xor   1
0000191E: 88           adc   a,b
0000191F: 0B           dec   bc
00001920: F4 10 84     call  p,8410h
00001923: 23           inc   hl
00001924: E6 04        and   4
00001926: EE 00        xor   0
00001928: 80           add   a,b
00001929: 00           nop
0000192A: 00           nop
0000192B: 20 F2        jr    nz,191Fh
0000192D: 02           ld    (bc),a
0000192E: 80           add   a,b
0000192F: 05           dec   b
00001930: 01 40 19     ld    bc,1940h
00001933: 02           ld    (bc),a
00001934: 00           nop
00001935: 00           nop
00001936: 00           nop
00001937: 80           add   a,b
00001938: 06 01        ld    b,1
0000193A: 40           ld    b,b
0000193B: 19           add   hl,de
0000193C: 02           ld    (bc),a
0000193D: 00           nop
0000193E: 00           nop
0000193F: 00           nop
00001940: EF           rst   28h
00001941: 2D           dec   l
00001942: BC           cp    h
00001943: 01 FC 01     ld    bc,1FCh
00001946: 9C           sbc   a,h
00001947: 38 46        jr    c,198Fh
00001949: 01 EE 01     ld    bc,1EEh
0000194C: A0           and   b
0000194D: 49           ld    c,c
0000194E: 50           ld    d,b
0000194F: 08           ex    af,af'
00001950: FC 00 EE     call  m,0EE00h
00001953: 00           nop
00001954: 80           add   a,b
00001955: 20 F2        jr    nz,1949h
00001957: 03           inc   bc
00001958: 80           add   a,b
00001959: 02           ld    (bc),a
0000195A: 01 73 19     ld    bc,1973h
0000195D: 00           nop
0000195E: 00           nop
0000195F: 00           nop
00001960: 03           inc   bc
00001961: 80           add   a,b
00001962: 05           dec   b
00001963: 01 03 1A     ld    bc,1A03h
00001966: 00           nop
00001967: 00           nop
00001968: 00           nop
00001969: 03           inc   bc
0000196A: 80           add   a,b
0000196B: 06 01        ld    b,1
0000196D: 78           ld    a,b
0000196E: 19           add   hl,de
0000196F: FF           rst   38h
00001970: 00           nop
00001971: 00           nop
00001972: 03           inc   bc
00001973: FE 03        cp    3
00001975: 03           inc   bc
00001976: 00           nop
00001977: 00           nop
00001978: EF           rst   28h
00001979: 2F           cpl
0000197A: FC 01 AB     call  m,0AB01h
0000197D: 15           dec   d
0000197E: A8           xor   b
0000197F: 10 EE        djnz  0EEh
00001981: 01 91 1E     ld    bc,1E91h
00001984: D4 10 91     call  nc,9110h
00001987: 10 E4        djnz  0E4h
00001989: 04           inc   b
0000198A: 8F           adc   a,a
0000198B: 00           nop
0000198C: 00           nop
0000198D: 08           ex    af,af'
0000198E: 8F           adc   a,a
0000198F: F0           ret   p
00001990: 1C           inc   e
00001991: 04           inc   b
00001992: F7           rst   30h
00001993: 00           nop
00001994: 02           ld    (bc),a
00001995: 86           add   a,(hl)
00001996: 19           add   hl,de
00001997: 91           sub   c
00001998: F2 1F 04     jp    p,41Fh
0000199B: 93           sub   e
0000199C: 00           nop
0000199D: 00           nop
0000199E: 08           ex    af,af'
0000199F: 93           sub   e
000019A0: 0E E1        ld    c,0E1h
000019A2: 04           inc   b
000019A3: 92           sub   d
000019A4: F2 21 04     jp    p,421h
000019A7: 94           sub   h
000019A8: 00           nop
000019A9: 00           nop
000019AA: 08           ex    af,af'
000019AB: 94           sub   h
000019AC: 0E DF        ld    c,0DFh
000019AE: 04           inc   b
000019AF: 93           sub   e
000019B0: F3           di
000019B1: 23           inc   hl
000019B2: 04           inc   b
000019B3: 95           sub   l
000019B4: 00           nop
000019B5: 00           nop
000019B6: 08           ex    af,af'
000019B7: 95           sub   l
000019B8: 0D           dec   c
000019B9: DD 04        inc   b
000019BB: 94           sub   h
000019BC: F4 25 04     call  p,425h
000019BF: 96           sub   (hl)
000019C0: 00           nop
000019C1: 00           nop
000019C2: 08           ex    af,af'
000019C3: 96           sub   (hl)
000019C4: 0C           inc   c
000019C5: DB 04        in    4
000019C7: 95           sub   l
000019C8: F4 28 04     call  p,428h
000019CB: 97           sub   a
000019CC: 00           nop
000019CD: 00           nop
000019CE: 08           ex    af,af'
000019CF: 97           sub   a
000019D0: 0C           inc   c
000019D1: D8           ret   c
000019D2: 04           inc   b
000019D3: F7           rst   30h
000019D4: 00           nop
000019D5: 04           inc   b
000019D6: C7           rst   0
000019D7: 19           add   hl,de
000019D8: 93           sub   e
000019D9: 0E E1        ld    c,0E1h
000019DB: 04           inc   b
000019DC: 91           sub   c
000019DD: 00           nop
000019DE: 00           nop
000019DF: 08           ex    af,af'
000019E0: 8F           adc   a,a
000019E1: F0           ret   p
000019E2: 1C           inc   e
000019E3: 04           inc   b
000019E4: 91           sub   c
000019E5: 10 E4        djnz  0E4h
000019E7: 04           inc   b
000019E8: 8F           adc   a,a
000019E9: 00           nop
000019EA: 00           nop
000019EB: 08           ex    af,af'
000019EC: 8F           adc   a,a
000019ED: F0           ret   p
000019EE: 1C           inc   e
000019EF: 04           inc   b
000019F0: 91           sub   c
000019F1: 10 E4        djnz  0E4h
000019F3: 04           inc   b
000019F4: 8F           adc   a,a
000019F5: 00           nop
000019F6: 00           nop
000019F7: 08           ex    af,af'
000019F8: 8F           adc   a,a
000019F9: F0           ret   p
000019FA: 1C           inc   e
000019FB: 04           inc   b
000019FC: EE 00        xor   0
000019FE: 80           add   a,b
000019FF: 00           nop
00001A00: 00           nop
00001A01: 30 F2        jr    nc,19F5h
00001A03: EF           rst   28h
00001A04: 2F           cpl
00001A05: F0           ret   p
00001A06: 0C           inc   c
00001A07: 80           add   a,b
00001A08: 08           ex    af,af'
00001A09: F6 7A        or    7Ah
00001A0B: 19           add   hl,de
00001A0C: 01 A0 06     ld    bc,6A0h
00001A0F: 01 16 1A     ld    bc,1A16h
00001A12: 00           nop
00001A13: 00           nop
00001A14: 00           nop
00001A15: 00           nop
00001A16: EF           rst   28h
00001A17: 30 B8        jr    nc,19D1h
00001A19: 9C           sbc   a,h
00001A1A: 4D           ld    c,l
00001A1B: 02           ld    (bc),a
00001A1C: B1           or    c
00001A1D: 6B           ld    l,e
00001A1E: 8F           adc   a,a
00001A1F: 02           ld    (bc),a
00001A20: AD           xor   l
00001A21: CD 7E 02     call  27Eh
00001A24: A9           xor   c
00001A25: 49           ld    c,c
00001A26: 02           ld    (bc),a
00001A27: 02           ld    (bc),a
00001A28: A6           and   (hl)
00001A29: 1D           dec   e
00001A2A: AA           xor   d
00001A2B: 02           ld    (bc),a
00001A2C: A2           and   d
00001A2D: 17           rla
00001A2E: 67           ld    h,a
00001A2F: 01 9E EF     ld    bc,0EF9Eh
00001A32: 3D           dec   a
00001A33: 01 9B 3A     ld    bc,3A9Bh
00001A36: 06 01        ld    b,1
00001A38: 97           sub   a
00001A39: FF           rst   38h
00001A3A: D8           ret   c
00001A3B: 01 93 B4     ld    bc,0B493h
00001A3E: BB           cp    e
00001A3F: 01 90 FC     ld    bc,0FC90h
00001A42: 56           ld    d,(hl)
00001A43: 02           ld    (bc),a
00001A44: 80           add   a,b
00001A45: 00           nop
00001A46: 00           nop
00001A47: 05           dec   b
00001A48: F2 01 A0     jp    p,0A001h
00001A4B: 02           ld    (bc),a
00001A4C: 01 53 1A     ld    bc,1A53h
00001A4F: 00           nop
00001A50: 00           nop
00001A51: 00           nop
00001A52: 00           nop
00001A53: FE 03        cp    3
00001A55: 03           inc   bc
00001A56: 00           nop
00001A57: 00           nop
00001A58: EF           rst   28h
00001A59: 31 83 00     ld    sp,83h
00001A5C: 00           nop
00001A5D: 02           ld    (bc),a
00001A5E: 90           sub   b
00001A5F: 32 AB 06     ld    (6ABh),a
00001A62: EE 01        xor   1
00001A64: 88           adc   a,b
00001A65: 64           ld    h,h
00001A66: 59           ld    e,c
00001A67: 01 EE 00     ld    bc,0EEh
00001A6A: 80           add   a,b
00001A6B: 00           nop
00001A6C: 00           nop
00001A6D: 10 F2        djnz  0F2h
00001A6F: 03           inc   bc
00001A70: 80           add   a,b
00001A71: 02           ld    (bc),a
00001A72: 01 8B 1A     ld    bc,1A8Bh
00001A75: 00           nop
00001A76: 00           nop
00001A77: 00           nop
00001A78: 00           nop
00001A79: 80           add   a,b
00001A7A: 05           dec   b
00001A7B: 01 98 1A     ld    bc,1A98h
00001A7E: 00           nop
00001A7F: 00           nop
00001A80: 00           nop
00001A81: 00           nop
00001A82: 80           add   a,b
00001A83: 06 01        ld    b,1
00001A85: A2           and   d
00001A86: 1A           ld    a,(de)
00001A87: 00           nop
00001A88: 00           nop
00001A89: 00           nop
00001A8A: 00           nop
00001A8B: FE 00        cp    0
00001A8D: 00           nop
00001A8E: 00           nop
00001A8F: 00           nop
00001A90: EF           rst   28h
00001A91: 33           inc   sp
00001A92: F8           ret   m
00001A93: AC           xor   h
00001A94: 1A           ld    a,(de)
00001A95: 80           add   a,b
00001A96: 30 F2        jr    nc,1A8Ah
00001A98: EF           rst   28h
00001A99: 33           inc   sp
00001A9A: 80           add   a,b
00001A9B: 04           inc   b
00001A9C: F8           ret   m
00001A9D: AC           xor   h
00001A9E: 1A           ld    a,(de)
00001A9F: 80           add   a,b
00001AA0: 28 F2        jr    z,1A94h
00001AA2: EF           rst   28h
00001AA3: 33           inc   sp
00001AA4: 80           add   a,b
00001AA5: 08           ex    af,af'
00001AA6: F8           ret   m
00001AA7: AC           xor   h
00001AA8: 1A           ld    a,(de)
00001AA9: 80           add   a,b
00001AAA: 20 F2        jr    nz,1A9Eh
00001AAC: C2 06 C4     jp    nz,0C406h
00001AAF: C6 C8        add   a,0C8h
00001AB1: CA CC CE     jp    z,0CECCh
00001AB4: D0           ret   nc
00001AB5: F9           ld    sp,hl
00001AB6: 01 80 02     ld    bc,280h
00001AB9: 01 C0 1A     ld    bc,1AC0h
00001ABC: 00           nop
00001ABD: 00           nop
00001ABE: 00           nop
00001ABF: 00           nop
00001AC0: FE 03        cp    3
00001AC2: 03           inc   bc
00001AC3: 00           nop
00001AC4: 00           nop
00001AC5: EF           rst   28h
00001AC6: 34           inc   (hl)
00001AC7: FB           ei
00001AC8: F4 FC 01     call  p,1FCh
00001ACB: 85           add   a,l
00001ACC: FC CF 04     call  m,4CFh
00001ACF: A2           and   d
00001AD0: E6 66        and   66h
00001AD2: 06 AB        ld    b,0ABh
00001AD4: DB FB        in    0FBh
00001AD6: 05           dec   b
00001AD7: FC 00 80     call  m,8000h
00001ADA: 20 FB        jr    nz,1AD7h
00001ADC: 18 EF        jr    1ACDh
00001ADE: 35           dec   (hl)
00001ADF: FC 01 C8     call  m,0C801h
00001AE2: 0B           dec   bc
00001AE3: 86           add   a,(hl)
00001AE4: 14           inc   d
00001AE5: FC 00 80     call  m,8000h
00001AE8: 20 F2        jr    nz,1ADCh
00001AEA: 01 80 02     ld    bc,280h
00001AED: 01 F4 1A     ld    bc,1AF4h
00001AF0: 00           nop
00001AF1: 00           nop
00001AF2: 00           nop
00001AF3: 00           nop
00001AF4: FE 03        cp    3
00001AF6: 03           inc   bc
00001AF7: 00           nop
00001AF8: 00           nop
00001AF9: EF           rst   28h
00001AFA: 38 A0        jr    c,1A9Ch
00001AFC: 02           ld    (bc),a
00001AFD: FC 01 EE     call  m,0EE01h
00001B00: 01 9D E3     ld    bc,0E39Dh
00001B03: A1           and   c
00001B04: 03           inc   bc
00001B05: A3           and   e
00001B06: 30 EC        jr    nc,1AF4h
00001B08: 02           ld    (bc),a
00001B09: EE 00        xor   0
00001B0B: F7           rst   30h
00001B0C: 00           nop
00001B0D: 03           inc   bc
00001B0E: FB           ei
00001B0F: 1A           ld    a,(de)
00001B10: FC 00 A0     call  m,0A000h
00001B13: 04           inc   b
00001B14: FC 01 EE     call  m,0EE01h
00001B17: 01 9D E3     ld    bc,0E39Dh
00001B1A: A1           and   c
00001B1B: 03           inc   bc
00001B1C: A3           and   e
00001B1D: 30 EC        jr    nc,1B0Bh
00001B1F: 02           ld    (bc),a
00001B20: FB           ei
00001B21: 01 F7 00     ld    bc,0F7h
00001B24: 10 18        djnz  18h
00001B26: 1B           dec   de
00001B27: FB           ei
00001B28: F0           ret   p
00001B29: FC 00 80     call  m,8000h
00001B2C: 40           ld    b,b
00001B2D: F2 03 80     jp    p,8003h
00001B30: 02           ld    (bc),a
00001B31: 01 4A 1B     ld    bc,1B4Ah
00001B34: F4 00 00     call  p,0
00001B37: 04           inc   b
00001B38: 80           add   a,b
00001B39: 05           dec   b
00001B3A: 01 94 1B     ld    bc,1B94h
00001B3D: F4 00 00     call  p,0
00001B40: 04           inc   b
00001B41: 80           add   a,b
00001B42: 06 01        ld    b,1
00001B44: A8           xor   b
00001B45: 1B           dec   de
00001B46: F5           push  af
00001B47: 00           nop
00001B48: 00           nop
00001B49: 04           inc   b
00001B4A: FE 02        cp    2
00001B4C: 03           inc   bc
00001B4D: 03           inc   bc
00001B4E: 00           nop
00001B4F: EF           rst   28h
00001B50: 39           add   hl,sp
00001B51: F0           ret   p
00001B52: 00           nop
00001B53: 90           sub   b
00001B54: 04           inc   b
00001B55: 8F           adc   a,a
00001B56: 8E           adc   a,(hl)
00001B57: F7           rst   30h
00001B58: 00           nop
00001B59: 02           ld    (bc),a
00001B5A: 51           ld    d,c
00001B5B: 1B           dec   de
00001B5C: F0           ret   p
00001B5D: 02           ld    (bc),a
00001B5E: 90           sub   b
00001B5F: 04           inc   b
00001B60: 8F           adc   a,a
00001B61: 8E           adc   a,(hl)
00001B62: F7           rst   30h
00001B63: 00           nop
00001B64: 02           ld    (bc),a
00001B65: 5E           ld    e,(hl)
00001B66: 1B           dec   de
00001B67: F0           ret   p
00001B68: 04           inc   b
00001B69: 90           sub   b
00001B6A: 03           inc   bc
00001B6B: 8F           adc   a,a
00001B6C: 8E           adc   a,(hl)
00001B6D: F7           rst   30h
00001B6E: 00           nop
00001B6F: 03           inc   bc
00001B70: 69           ld    l,c
00001B71: 1B           dec   de
00001B72: F0           ret   p
00001B73: 08           ex    af,af'
00001B74: 90           sub   b
00001B75: 03           inc   bc
00001B76: 8F           adc   a,a
00001B77: 8E           adc   a,(hl)
00001B78: F7           rst   30h
00001B79: 00           nop
00001B7A: 03           inc   bc
00001B7B: 74           ld    (hl),h
00001B7C: 1B           dec   de
00001B7D: F0           ret   p
00001B7E: 0A           ld    a,(bc)
00001B7F: 90           sub   b
00001B80: 02           ld    (bc),a
00001B81: 8F           adc   a,a
00001B82: 8E           adc   a,(hl)
00001B83: F7           rst   30h
00001B84: 00           nop
00001B85: 0C           inc   c
00001B86: 7F           ld    a,a
00001B87: 1B           dec   de
00001B88: F0           ret   p
00001B89: 20 90        jr    nz,1B1Bh
00001B8B: 01 8F 8E     ld    bc,8E8Fh
00001B8E: F7           rst   30h
00001B8F: 00           nop
00001B90: 0C           inc   c
00001B91: 8A           adc   a,d
00001B92: 1B           dec   de
00001B93: F2 EF 3A     jp    p,3AEFh
00001B96: BD           cp    l
00001B97: 02           ld    (bc),a
00001B98: 80           add   a,b
00001B99: 01 B7 02     ld    bc,2B7h
00001B9C: 80           add   a,b
00001B9D: 01 F7 00     ld    bc,0F7h
00001BA0: 08           ex    af,af'
00001BA1: 96           sub   (hl)
00001BA2: 1B           dec   de
00001BA3: 93           sub   e
00001BA4: 70           ld    (hl),b
00001BA5: 80           add   a,b
00001BA6: 40           ld    b,b
00001BA7: F2 EF 3B     jp    p,3BEFh
00001BAA: E9           jp    hl
00001BAB: 0D           dec   c
00001BAC: EA 07 C0     jp    pe,0C007h
00001BAF: 04           inc   b
00001BB0: 80           add   a,b
00001BB1: 90           sub   b
00001BB2: 80           add   a,b
00001BB3: BD           cp    l
00001BB4: 04           inc   b
00001BB5: 80           add   a,b
00001BB6: 02           ld    (bc),a
00001BB7: FC 01 BD     call  m,0BD01h
00001BBA: 0F           rrca
00001BBB: B1           or    c
00001BBC: 20 FC        jr    nz,1BBAh
00001BBE: 00           nop
00001BBF: EE 01        xor   1
00001BC1: 8D           adc   a,l
00001BC2: 60           ld    h,b
00001BC3: EE 00        xor   0
00001BC5: 80           add   a,b
00001BC6: 40           ld    b,b
00001BC7: F2 03 80     jp    p,8003h
00001BCA: 02           ld    (bc),a
00001BCB: 01 E4 1B     ld    bc,1BE4h
00001BCE: F4 00 00     call  p,0
00001BD1: 04           inc   b
00001BD2: 80           add   a,b
00001BD3: 05           dec   b
00001BD4: 01 FD 1B     ld    bc,1BFDh
00001BD7: F4 00 00     call  p,0
00001BDA: 04           inc   b
00001BDB: 80           add   a,b
00001BDC: 06 01        ld    b,1
00001BDE: 08           ex    af,af'
00001BDF: 1C           inc   e
00001BE0: F5           push  af
00001BE1: 00           nop
00001BE2: 00           nop
00001BE3: 04           inc   b
00001BE4: FE 03        cp    3
00001BE6: 02           ld    (bc),a
00001BE7: 01 00 EF     ld    bc,0EF00h
00001BEA: 3C           inc   a
00001BEB: 90           sub   b
00001BEC: 02           ld    (bc),a
00001BED: EE 01        xor   1
00001BEF: 8F           adc   a,a
00001BF0: 90           sub   b
00001BF1: 02           ld    (bc),a
00001BF2: 8F           adc   a,a
00001BF3: F7           rst   30h
00001BF4: 00           nop
00001BF5: 0C           inc   c
00001BF6: F0           ret   p
00001BF7: 1B           dec   de
00001BF8: EE 00        xor   0
00001BFA: 80           add   a,b
00001BFB: 04           inc   b
00001BFC: F2 EF 3D     jp    p,3DEFh
00001BFF: A8           xor   b
00001C00: 08           ex    af,af'
00001C01: 80           add   a,b
00001C02: 04           inc   b
00001C03: 96           sub   (hl)
00001C04: 14           inc   d
00001C05: 80           add   a,b
00001C06: 20 F2        jr    nz,1BFAh
00001C08: EF           rst   28h
00001C09: 3E FC        ld    a,0FCh
00001C0B: 01 8D E9     ld    bc,0E98Dh
00001C0E: 68           ld    l,b
00001C0F: 0C           inc   c
00001C10: FC 00 EE     call  m,0EE00h
00001C13: 01 8E 18     ld    bc,188Eh
00001C16: EE 00        xor   0
00001C18: 80           add   a,b
00001C19: 10 F2        djnz  0F2h
00001C1B: 03           inc   bc
00001C1C: A0           and   b
00001C1D: 02           ld    (bc),a
00001C1E: 01 37 1C     ld    bc,1C37h
00001C21: F8           ret   m
00001C22: 00           nop
00001C23: 00           nop
00001C24: 00           nop
00001C25: 80           add   a,b
00001C26: 05           dec   b
00001C27: 01 6E 1C     ld    bc,1C6Eh
00001C2A: F1           pop   af
00001C2B: 00           nop
00001C2C: 00           nop
00001C2D: 00           nop
00001C2E: 80           add   a,b
00001C2F: 06 01        ld    b,1
00001C31: 6C           ld    l,h
00001C32: 1C           inc   e
00001C33: F8           ret   m
00001C34: 02           ld    (bc),a
00001C35: 00           nop
00001C36: 00           nop
00001C37: FE 02        cp    2
00001C39: 03           inc   bc
00001C3A: 03           inc   bc
00001C3B: 00           nop
00001C3C: EF           rst   28h
00001C3D: 1E EF        ld    e,0EFh
00001C3F: 1E 87        ld    e,87h
00001C41: 00           nop
00001C42: 00           nop
00001C43: 03           inc   bc
00001C44: 80           add   a,b
00001C45: 00           nop
00001C46: 00           nop
00001C47: 03           inc   bc
00001C48: 93           sub   e
00001C49: 1E CD        ld    e,0CDh
00001C4B: 06 80        ld    b,80h
00001C4D: 00           nop
00001C4E: 00           nop
00001C4F: 03           inc   bc
00001C50: F7           rst   30h
00001C51: 00           nop
00001C52: 10 3E        djnz  3Eh
00001C54: 1C           inc   e
00001C55: FE 02        cp    2
00001C57: 03           inc   bc
00001C58: 01 01 EF     ld    bc,0EF01h
00001C5B: 37           scf
00001C5C: 8D           adc   a,l
00001C5D: E8           ret   pe
00001C5E: 50           ld    d,b
00001C5F: 03           inc   bc
00001C60: E6 01        and   1
00001C62: F7           rst   30h
00001C63: 00           nop
00001C64: 14           inc   d
00001C65: 55           ld    d,l
00001C66: 1C           inc   e
00001C67: 80           add   a,b
00001C68: 00           nop
00001C69: 00           nop
00001C6A: 10 F2        djnz  0F2h
00001C6C: 80           add   a,b
00001C6D: 0A           ld    a,(bc)
00001C6E: EF           rst   28h
00001C6F: 1F           rra
00001C70: A5           and   l
00001C71: 03           inc   bc
00001C72: EE 01        xor   1
00001C74: B7           or    a
00001C75: 01 EE 00     ld    bc,0EEh
00001C78: 80           add   a,b
00001C79: 02           ld    (bc),a
00001C7A: FC 01 A5     call  m,0A501h
00001C7D: 0A           ld    a,(bc)
00001C7E: BF           cp    a
00001C7F: 08           ex    af,af'
00001C80: FC 00 80     call  m,8000h
00001C83: 04           inc   b
00001C84: F7           rst   30h
00001C85: 00           nop
00001C86: 12           ld    (de),a
00001C87: 6E           ld    l,(hl)
00001C88: 1C           inc   e
00001C89: FC 01 A5     call  m,0A501h
00001C8C: 02           ld    (bc),a
00001C8D: F1           pop   af
00001C8E: 18 EE        jr    1C7Eh
00001C90: 01 F7 00     ld    bc,0F7h
00001C93: 06 89        ld    b,89h
00001C95: 1C           inc   e
00001C96: FC 00 EE     call  m,0EE00h
00001C99: 00           nop
00001C9A: 80           add   a,b
00001C9B: 20 F2        jr    nz,1C8Fh
00001C9D: 01 80 02     ld    bc,280h
00001CA0: 01 A7 1C     ld    bc,1CA7h
00001CA3: F8           ret   m
00001CA4: 00           nop
00001CA5: 00           nop
00001CA6: 00           nop
00001CA7: FE 02        cp    2
00001CA9: 03           inc   bc
00001CAA: 01 01 EF     ld    bc,0EF01h
00001CAD: 3F           ccf
00001CAE: FC 01 8D     call  m,8D01h
00001CB1: E8           ret   pe
00001CB2: 50           ld    d,b
00001CB3: 0C           inc   c
00001CB4: F2 00 F3     jp    p,0F300h
00001CB7: 31 FF 1F     ld    sp,1FFFh
00001CBA: 3E 01        ld    a,1
00001CBC: 32 7F 01     ld    (17Fh),a
`

## Byte signature

Entry-point signature: 31 FF 1F AF 21 05 1D 11 06 1D 01 F9 02 77 ED B0

The signature is located at driver offset 0x0069. Driver ROM offset: 0x0001919E; driver size: 0x1CC0 bytes.
