; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0044FC: 0044FC-00450E (confirmed: executed in the CDL runs)

sub_0044FC:
		lea     sub_00450E(pc),a0
		lea     ($F200).w,a1
		moveq.l #$6D,d0
loc_004506:
		move.l  (a0)+,(a1)+
		dbf     d0,loc_004506
		rts
