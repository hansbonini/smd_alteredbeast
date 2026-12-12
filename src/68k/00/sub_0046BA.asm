; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0046BA: 0046BA-0046DC (confirmed: executed in the CDL runs)

sub_0046BA:
		lea     ($00C00000).l,a5
		move.l  #$00800000,d3
loc_0046C6:
		move.l  d7,($00C00004).l
		move.w  d6,d2
loc_0046CE:
		move.w  (a6)+,(a5)
		dbf     d2,loc_0046CE
		add.l   d3,d7
		dbf     d5,loc_0046C6
		rts
