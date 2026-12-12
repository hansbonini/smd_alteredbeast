; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0079B2: 0079B2-007A9A (confirmed: executed in the CDL runs)

sub_0079B2:
		bsr.w   sub_00419A
		jsr     (sub_00224C).l
		bne.w   loc_0079C2
		rts
loc_0079C2:
		subq.b  #$03,d0
		beq.w   sub_0079FE
		move.b  #$02,$0001(a0)
		move.b  #$00,$0010(a0)
		move.l  #$FFFD0000,$001C(a0)
		move.l  #$FFFD0000,d2
		move.w  #$0018,d3
		tst.b   d1
		beq.s   loc_0079F4
		move.l  #$00030000,d2
		move.w  #$0014,d3
loc_0079F4:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		rts
sub_0079FE:
		move.b  #$00,$0001(a0)
		move.b  d1,$002A(a0)
		move.w  #$0002,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_007A1A:
		move.l  #Anim_03F968,d1
		move.b  #$04,d2
		move.b  #$02,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$01,$0001(a0)
		move.l  #$FFFD0000,d1
		move.l  #$FFFF8000,d2
		btst.b  #$02,$000F(a0)
		bne.s   loc_007A56
		move.l  #$00030000,d1
		move.l  #$00008000,d2
loc_007A56:
		tst.b   $002A(a0)
		bne.s   loc_007A84
		move.l  d1,$0020(a0)
		move.l  d1,$0030(a0)
		move.b  #$50,$0035(a0)
		move.b  #$02,$0036(a0)
		bset.b  #$01,$0002(a0)
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		rts
loc_007A84:
		move.l  d2,$0020(a0)
		addq.w  #$0008,$000E(a0)
		move.b  #$08,$0011(a0)
		move.b  #$08,$0012(a0)
		rts
