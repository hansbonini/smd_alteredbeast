; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0045BE: 0045BE-0045CC (confirmed: executed in the CDL runs)

sub_0045BE:
		move.l  #$6C000002,d7
		move.w  #$03BF,d6
		bra.w   sub_004614
