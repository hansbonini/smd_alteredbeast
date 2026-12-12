; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005D10: 005D10-005D2A (confirmed: executed in the CDL runs)

sub_005D10:
		moveq.l #$B6,d7
		jsr     (sub_004AF2).l
		move.w  #$0008,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
