; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008910: 008910-0089B8 (confirmed: executed in the CDL runs)

sub_008910:
		move.l  #$FFFE8000,d2
		move.w  #$0018,d3
		tst.b   d1
		beq.s   loc_008928
		move.l  #$00018000,d2
		move.w  #$0014,d3
loc_008928:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
loc_008940:
		bsr.s   sub_008910
		move.b  #$07,$0001(a0)
		move.b  #$18,$0034(a0)
		move.l  #$00000000,$0020(a0)
		move.l  #$00000000,$001C(a0)
		moveq.l #$a7,d7
		jsr     (sub_004AF2).l
		rts
loc_008968:
		move.b  d1,$002A(a0)
		move.b  #$00,$0001(a0)
		move.l  #$FFFC0000,$001C(a0)
		move.b  #$14,$0034(a0)
		move.l  #$00020000,d2
		move.w  #$0014,d3
		tst.b   d1
		bne.s   loc_008998
		move.w  #$0018,d3
		move.l  #$FFFE0000,d2
loc_008998:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bsr.w   sub_0089B8
		jsr     (sub_00419A).l
		rts
