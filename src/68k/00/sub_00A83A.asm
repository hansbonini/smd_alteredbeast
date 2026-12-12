; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A83A: 00A83A-00A86E (confirmed: executed in the CDL runs)

sub_00A83A:
		lea     (data_00A892).l,a0
		moveq.l #$10,d0
loc_00A842:
		move.w  (a0)+,($00C00004).l
		dbf     d0,loc_00A842
		lea     (data_00A892).l,a0
		lea     ($B10A).w,a1
		move.l  (a0)+,(a1)+
		move.l  (a0)+,(a1)+
		move.w  (a0)+,(a1)+
		move.l  #$C0000000,($00C00004).l
		move.w  #$0000,($00C00000).l
