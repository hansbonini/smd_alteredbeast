; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003F76: 003F76-003FDC (confirmed: executed in the CDL runs)

sub_003F76:
		moveq.l #$00,d0
		move.w  (a1)+,d0
		cmp.w   (a1),d0
		beq.s   loc_003FC0
		move.l  d1,($00C00004).l
		move.w  d0,(a1)
		lea     (TileLists).l,a2
		lea     ($00C00000).l,a5
		asl.w   #$02,d0
		movea.l $00(a2,d0.w),a2
		moveq.l #$00,d7
		move.w  (a2)+,d0
loc_003F9C:
		move.w  (a2)+,d1
		bmi.w   loc_003FC2
		move.w  (a2)+,d2
		lea     $00(a3,d2.w),a4
loc_003FA8:
		move.l  (a4)+,(a5)
		move.l  (a4)+,(a5)
		move.l  (a4)+,(a5)
		move.l  (a4)+,(a5)
		move.l  (a4)+,(a5)
		move.l  (a4)+,(a5)
		move.l  (a4)+,(a5)
		move.l  (a4)+,(a5)
		dbf     d1,loc_003FA8
loc_003FBC:
		dbf     d0,loc_003F9C
loc_003FC0:
		rts
loc_003FC2:
		bclr.l  #$0F,d1
loc_003FC6:
		move.l  d7,(a5)
		move.l  d7,(a5)
		move.l  d7,(a5)
		move.l  d7,(a5)
		move.l  d7,(a5)
		move.l  d7,(a5)
		move.l  d7,(a5)
		move.l  d7,(a5)
		dbf     d1,loc_003FC6
		bra.s   loc_003FBC
