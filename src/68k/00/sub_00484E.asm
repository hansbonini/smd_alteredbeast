; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00484E: 00484E-00488E (confirmed: executed in the CDL runs)

sub_00484E:
		move.b  #$00,(a1)
		nop
		nop
		nop
		move.b  (a1),d1
		nop
		nop
		nop
		move.b  #$40,(a1)
		asl.w   #$02,d1
		move.w  d1,d2
		move.b  (a1),d0
		andi.w  #$0030,d2
		beq.w   loc_004876
		move.w  #$00FF,d1
loc_004876:
		andi.w  #$003F,d0
		andi.w  #$00C0,d1
		or.w    d1,d0
		not.w   d0
		eor.b   d0,(a0)
		move.b  (a0),d1
		move.b  d0,(a0)+
		and.w   d1,d0
		move.b  d0,(a0)+
		rts
