; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004AB6: 004AB6-004AC4 (confirmed: executed in the CDL runs)

sub_004AB6:
		move.w  #$0001,($FE1E).w
		move.w  #$8006,($FE1A).w
		rts
