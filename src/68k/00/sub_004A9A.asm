; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004A9A: 004A9A-004AA8 (confirmed: executed in the CDL runs)

sub_004A9A:
		move.w  #$0001,($FE1E).w
		move.w  #$8004,($FE1A).w
		rts
