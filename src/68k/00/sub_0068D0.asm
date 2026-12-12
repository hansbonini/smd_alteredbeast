; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0068D0: 0068D0-00698A (confirmed: executed in the CDL runs)

sub_0068D0:
		move.w  #$000A,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_0068E2:
		addi.l  #$00004000,$001C(a0)
		subq.b  #$01,$0030(a0)
		beq.s   loc_006916
		btst.b  #$07,$001D(a0)
		beq.s   loc_0068FA
		rts
loc_0068FA:
		move.b  #$01,$0010(a0)
		bsr.w   sub_0067CC
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcs.w   loc_006916
		rts
loc_006916:
		cmpi.b  #$0B,$0000(a0)
		bne.w   sub_004120
		bsr.w   sub_00698A
		bsr.w   sub_004CBA
		move.l  $0014(a0),$0014(a6)
		move.l  $0018(a0),$0018(a6)
		move.b  #$08,$0000(a6)
		move.l  #$00020000,$0020(a6)
		move.l  #$FFFFF800,$0030(a6)
		move.b  #$00,$0001(a6)
		move.b  ($B104).w,d1
		andi.b  #$06,d1
		bne.s   loc_006986
		bsr.w   sub_004CBA
		move.l  $0014(a0),$0014(a6)
		move.l  $0018(a0),$0018(a6)
		move.b  #$08,$0000(a6)
		move.l  #$FFFE0000,$0020(a6)
		move.l  #$00000800,$0030(a6)
		move.b  #$00,$0001(a6)
loc_006986:
		bra.w   sub_004120
