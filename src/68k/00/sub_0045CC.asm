; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0045CC: 0045CC-0045EE (confirmed: executed in the CDL runs)

sub_0045CC:
		bsr.w   sub_004180
		lea     ($B800).w,a6
		moveq.l #$00,d6
		move.w  #$013F,d7
loc_0045DA:
		move.w  d6,(a6)+
		dbf     d7,loc_0045DA
		move.l  #$68000002,d7
		move.w  #$013F,d6
		bra.w   sub_004614
