; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00747A: 00747A-00756A (confirmed: executed in the CDL runs)

sub_00747A:
		move.w  #$0006,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_00748C:
		move.l  #$00030000,$001C(a0)
		move.b  #$07,$0001(a0)
		rts
loc_00749C:
		move.b  #$01,$0030(a0)
		move.b  #$00,$0032(a0)
		move.b  #$01,$002B(a1)
		move.b  #$02,$0024(a1)
		move.w  #$000C,d2
		tst.b   d5
		beq.s   loc_0074F6
		move.w  #$0010,d2
		bra.s   loc_0074F6
loc_0074C2:
		move.b  #$20,$0030(a0)
		move.b  #$01,$0032(a0)
		move.w  #$000C,d2
		btst.l  #$07,d0
		beq.s   loc_0074DC
		move.w  #$0010,d2
loc_0074DC:
		cmpi.b  #$08,$0024(a1)
		beq.s   loc_0074F4
		cmpi.b  #$09,$0024(a1)
		beq.s   loc_0074F4
		cmpi.b  #$0A,$0024(a1)
		bne.s   loc_0074F6
loc_0074F4:
		addq.w  #$0008,d2
loc_0074F6:
		move.w  d2,$000E(a0)
		move.b  #$00,$0010(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$04,$0001(a0)
		bset.b  #$01,$0002(a0)
		rts
loc_007516:
		move.w  #$FFF5,$002C(a0)
		move.l  #Anim_03FDD4,d1
		move.b  #$02,d2
		move.b  #$06,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$01,$0001(a0)
		move.b  #$08,$0011(a0)
		move.b  #$08,$0012(a0)
		move.b  #$01,$0033(a0)
		move.l  #$FFFF4000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_00755E
		move.l  #$0000C000,d1
loc_00755E:
		move.l  d1,$0020(a0)
		move.b  #$20,$0030(a0)
		rts
