; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0057C8: 0057C8-0057E4 (confirmed: executed in the CDL runs)

sub_0057C8:
		tst.b   $0034(a0)
		beq.s   loc_0057D4
		subq.b  #$01,$0034(a0)
		rts
loc_0057D4:
		move.l  #$00000000,$001C(a0)
		move.b  #$03,$0001(a0)
		rts
