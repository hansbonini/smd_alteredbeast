; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008D84: 008D84-008DC8 (confirmed: executed in the CDL runs)

sub_008D84:
		lea     ($00C00000).l,a5
		move.w  #$8F20,($00C00004).l
		moveq.l #$00,d1
		move.l  #$6C000002,($00C00004).l
		move.w  #$001B,d0
loc_008DA2:
		move.w  d1,(a5)
		dbf     d0,loc_008DA2
		moveq.l #$00,d1
		move.l  #$6C020002,($00C00004).l
		move.w  #$001B,d0
loc_008DB8:
		move.w  d1,(a5)
		dbf     d0,loc_008DB8
		move.w  #$8F02,($00C00004).l
		rts
