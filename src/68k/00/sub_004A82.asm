; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004A82: 004A82-004A8E (confirmed: executed in the CDL runs)

sub_004A82:
		move.w  d7,($FE1E).w
		move.w  #$8002,($FE1A).w
		rts
