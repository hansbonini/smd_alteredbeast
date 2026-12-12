; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005F18: 005F18-005FB6 (confirmed: executed in the CDL runs)

sub_005F18:
		bset.b  #$00,$0036(a0)
		beq.s   loc_005F44
		cmpi.w  #$00B0,$0014(a0)
		bcc.s   loc_005F42
		bclr.b  #$00,$0036(a0)
		move.b  #$04,$0001(a0)
		move.b  #$10,$003A(a0)
		move.l  #$00000000,$001C(a0)
loc_005F42:
		rts
loc_005F44:
		move.l  #$FFFF0000,d0
		move.w  #$0004,d1
		btst.b  #$02,$000F(a0)
		beq.s   loc_005F60
		move.l  #$00010000,d0
		move.w  #$0008,d1
loc_005F60:
		move.l  d0,$0020(a0)
		move.w  d1,$000E(a0)
		move.l  #$FFFF0000,$001C(a0)
		rts
loc_005F72:
		bset.b  #$00,$0002(a0)
		move.l  #Anim_040364,d1
		move.b  #$02,d2
		move.b  #$02,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		tst.w   $000E(a0)
		bne.s   loc_005F9A
		move.w  #$0008,$000E(a0)
loc_005F9A:
		move.b  #$06,$0011(a0)
		move.b  #$06,$0012(a0)
		move.b  #$00,$0001(a0)
		moveq.l #$a0,d7
		jsr     (sub_004AF2).l
		rts
