; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0046E4: 0046E4-0046F4 (confirmed: executed in the CDL runs)

sub_0046E4:
		bclr.b  #$06,($B10D).w
loc_0046EA:
		move.w  ($B10C).w,($00C00004).l
		rts
