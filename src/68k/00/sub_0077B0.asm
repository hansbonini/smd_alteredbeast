; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0077B0: 0077B0-007830 (confirmed: executed in the CDL runs)

sub_0077B0:
		move.w  #$0008,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_0077C2:
		move.l  #Anim_04068C,d1
		move.b  #$02,d2
		move.b  #$02,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$08,$0011(a0)
		move.b  #$08,$0012(a0)
		move.b  #$01,$0001(a0)
		moveq.l #$a0,d7
		jsr     (sub_004AF2).l
loc_0077F2:
		move.l  #$FFFF0000,$001C(a0)
		move.l  #$00002000,$0030(a0)
		move.w  #$1010,$0034(a0)
		move.l  #$00000000,$0014(a0)
		move.w  #$00C0,$0014(a0)
loc_007816:
		move.l  #$FFFF4000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_00782A
		move.l  #$0000C000,d1
loc_00782A:
		move.l  d1,$0020(a0)
		rts
