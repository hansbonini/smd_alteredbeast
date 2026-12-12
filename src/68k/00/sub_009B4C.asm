; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009B4C: 009B4C-009B6E (confirmed: executed in the CDL runs)

sub_009B4C:
		lea     ($00C00000).l,a5
		move.l  #$01000000,d3
loc_009B58:
		move.l  d7,($00C00004).l
		move.w  d6,d2
loc_009B60:
		move.w  (a6)+,(a5)
		dbf     d2,loc_009B60
		add.l   d3,d7
		dbf     d5,loc_009B58
		rts
