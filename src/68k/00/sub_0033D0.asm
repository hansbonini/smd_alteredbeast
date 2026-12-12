; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0033D0: 0033D0-0033EA (confirmed: executed in the CDL runs)

sub_0033D0:
		tst.b   $0010(a0)
		beq.w   loc_0033DE
		moveq.l #$40,d0
		jmp     sub_003CA4(pc)
loc_0033DE:
		move.l  #$FFFA0000,$001C(a0)
		bra.w   loc_003314
