; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002152: 002152-0021C4 (traced: reached by the static sweep)

sub_002152:
		btst.b  #$03,$003A(a0)
		bne.s   loc_00215C
		rts
loc_00215C:
		bset.b  #$02,$003A(a0)
		bne.s   loc_002188
		cmpi.b  #$0C,$0025(a0)
		beq.s   loc_00217E
		cmpi.b  #$30,$0025(a0)
		beq.s   loc_00217E
		cmpi.b  #$48,$0025(a0)
		bne.w   loc_002182
loc_00217E:
		addq.b  #$01,$003C(a0)
loc_002182:
		move.b  #$20,$003D(a0)
loc_002188:
		moveq.l #$00,d0
		move.b  $003C(a0),d0
		btst.b  #$00,$003D(a0)
		bne.s   loc_00219E
		lea     (Palette_0021D4).l,a6
		bra.s   loc_0021AA
loc_00219E:
		lsl.w   #$02,d0
		lea     (PaletteTable_21C4).l,a1
		adda.l  d0,a1
		movea.l (a1),a6
loc_0021AA:
		jsr     sub_0047B0(pc)
		subq.b  #$01,$003D(a0)
		beq.s   loc_0021B6
		rts
loc_0021B6:
		bclr.b  #$03,$003A(a0)
		bclr.b  #$02,$003A(a0)
		rts
