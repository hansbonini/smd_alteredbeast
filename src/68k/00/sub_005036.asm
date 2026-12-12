; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005036: 005036-00505E (confirmed: executed in the CDL runs)

sub_005036:
		cmpi.w  #$0130,$0014(a0)
		beq.s   loc_005040
		rts
loc_005040:
		move.l  #$00000000,$001C(a0)
		move.w  #$0130,$0014(a0)
		andi.l  #$FFFF0000,$0014(a0)
		move.b  #$03,$0001(a0)
		rts
