; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0062B0: 0062B0-0062BC (confirmed: executed in the CDL runs)

sub_0062B0:
		addq.b  #$01,($B15D).w
		move.b  #$01,$0026(a0)
		rts
