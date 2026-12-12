; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009F3E: 009F3E-009F46 (confirmed: executed in the CDL runs)

sub_009F3E:
		move.l  d0,(a0)
		dbf     d1,sub_009F3E
		rts
