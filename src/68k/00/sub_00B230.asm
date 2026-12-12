; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B230: 00B230-00B288 (confirmed: executed in the CDL runs)

sub_00B230:
		cmpi.w  #$0014,d0
		bls.s   loc_00B238
		moveq.l #$14,d0
loc_00B238:
		move.w  d0,d1
		addq.w  #$0003,d1
		andi.w  #$001C,d1
		move.l  (a0)+,($00C00004).l
		lea     data_00B288(pc,d1.w),a1
		move.l  (a1)+,(a5)
		move.l  (a1)+,(a5)
		move.l  (a1)+,(a5)
		move.l  (a1)+,(a5)
		move.l  (a1)+,(a5)
		movea.w (a0)+,a1
		move.w  #$0148,(a1)+
		move.l  (a0)+,(a1)+
		move.w  d0,d1
		beq.s   loc_00B282
		subq.w  #$0001,d1
		andi.w  #$00FC,d1
		asl.w   #$02,d1
		move.w  (a0)+,d2
		sub.w   d1,d2
		move.w  d2,(a1)
		movea.w (a0),a1
		andi.w  #$0003,d0
		add.w   d0,d0
		move.w  data_00B2B0(pc,d0.w),(a1)
		bset.b  #$00,($B14A).w
		rts
loc_00B282:
		move.w  #$0001,(a1)
		rts
