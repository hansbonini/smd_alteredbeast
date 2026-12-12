; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00450E: 00450E-004522 (confirmed: executed in the CDL runs)

sub_00450E:
		lea     ($00C00004).l,a5
		move.l  d0,(a5)
		move.l  d1,(a5)
		move.w  d2,(a5)
		move.w  d3,(a5)
		swap    d3
		move.w  d3,(a5)
		rts
