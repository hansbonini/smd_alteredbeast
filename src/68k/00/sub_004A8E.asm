; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004A8E: 004A8E-004A9A (confirmed: executed in the CDL runs)

sub_004A8E:
		move.w  d7,($FE1E).w
		move.w  #$8003,($FE1A).w
		rts
