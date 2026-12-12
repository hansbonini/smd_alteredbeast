; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B1F8: 00B1F8-00B214 (confirmed: executed in the CDL runs)

sub_00B1F8:
		subq.w  #$0002,d0
		bpl.s   loc_00B1FE
		moveq.l #$00,d0
loc_00B1FE:
		asl.w   #$07,d0
		lea     (Tiles_07FD68).l,a1
		lea     $00(a1,d0.w),a1
		moveq.l #$1F,d0
loc_00B20C:
		move.l  (a1)+,(a5)
		dbf     d0,loc_00B20C
		rts
