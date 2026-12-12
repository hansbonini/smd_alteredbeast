; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00793A: 00793A-007984 (confirmed: executed in the CDL runs)

sub_00793A:
		addi.l  #$00004000,$001C(a0)
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_007954
		rts
loc_007954:
		move.b  #$03,$0001(a0)
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		neg.l   $0020(a0)
		move.l  $0020(a0),$0030(a0)
		move.b  #$10,$0034(a0)
		move.l  #$00000000,$0020(a0)
		rts
