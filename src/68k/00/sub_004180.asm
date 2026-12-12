; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004180: 004180-00419A (confirmed: executed in the CDL runs)

sub_004180:
		movem.l d5/a0,-(a7)
		move.w  #$004E,d5
		lea     ($D000).w,a0
loc_00418C:
		bsr.s   sub_004120
		movea.w a6,a0
		dbf     d5,loc_00418C
		movem.l (a7)+,d5/a0
		rts
