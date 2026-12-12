; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002E24: 002E24-002E3C (confirmed: executed in the CDL runs)

sub_002E24:
		moveq.l #$2C,d0
		jsr     sub_003CA4(pc)
		btst.b  #$07,$0025(a0)
		bne.s   sub_002E3C
		tst.b   $0010(a0)
		beq.w   sub_0030C6
		rts
