; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004AA8: 004AA8-004AB6 (confirmed: executed in the CDL runs)

sub_004AA8:
		move.w  #$0001,($FE1E).w
		move.w  #$8005,($FE1A).w
		rts
