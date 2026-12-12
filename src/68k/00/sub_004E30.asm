; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004E30: 004E30-004EF6 (confirmed: executed in the CDL runs)

sub_004E30:
		cmpi.w  #$0190,$0018(a0)
		bhi.s   loc_004E4C
		move.l  #$00000000,$0020(a0)
		bset.b  #$07,($B200).w
		bset.b  #$00,$0002(a0)
loc_004E4C:
		bsr.w   sub_00224C
		tst.b   $0010(a0)
		bne.w   sub_00419A
		subq.b  #$01,$0030(a0)
		beq.s   loc_004E60
		rts
loc_004E60:
		move.b  #$20,$0030(a0)
		move.b  #$01,$0010(a0)
		btst.b  #$07,($B200).w
		bne.s   loc_004E76
		rts
loc_004E76:
		subq.b  #$01,$0034(a0)
		beq.s   loc_004E7E
		rts
loc_004E7E:
		tst.b   $002A(a0)
		bne.w   loc_004EDC
		move.b  ($B104).w,d1
		andi.b  #$06,d1
		cmpi.b  #$06,d1
		bne.s   loc_004E96
		rts
loc_004E96:
		move.b  #$00,d1
		btst.b  #$01,($B104).w
		bne.s   loc_004EB0
		addq.b  #$01,d1
		cmpi.w  #$0003,($D02A).w
		bcs.s   loc_004EB2
		addq.b  #$01,d1
		bra.s   loc_004EB2
loc_004EB0:
		addq.b  #$02,d1
loc_004EB2:
		btst.b  #$02,($B104).w
		bne.s   loc_004EC8
		addq.b  #$01,d1
		cmpi.w  #$0003,($D06A).w
		bcs.s   loc_004ECA
		addq.b  #$01,d1
		bra.s   loc_004ECA
loc_004EC8:
		addq.b  #$02,d1
loc_004ECA:
		cmpi.b  #$04,d1
		beq.w   loc_004EDC
		bclr.b  #$07,($B200).w
		bra.w   sub_004F64
loc_004EDC:
		move.b  #$01,$0035(a0)
		move.b  #$80,$0036(a0)
		jsr     (sub_0048C0).l
		jsr     (sub_004AA8).l
		rts
