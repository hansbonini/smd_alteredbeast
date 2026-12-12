; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004CDE: 004CDE-004CFE (confirmed: executed in the CDL runs)

sub_004CDE:
		lea     ($B700).w,a1
		lea     ($D380).w,a2
		moveq.l #$40,d1
		moveq.l #$3E,d0
loc_004CEA:
		move.w  a2,(a1)+
		adda.l  d1,a2
		dbf     d0,loc_004CEA
		clr.w   ($B14C).w
		move.w  #$007E,($B14E).w
		rts
