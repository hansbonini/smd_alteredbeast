; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000234: 000234-00023E (confirmed: executed in the CDL runs)

sub_000234:
		clr.b   $0010(a0)
		move.b  #$01,$0012(a0)
