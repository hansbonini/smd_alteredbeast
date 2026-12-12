; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C358: 00C358-00C3AA (confirmed: executed in the CDL runs)

sub_00C358:
		move.b  (a0)+,d0
loc_00C35A:
		cmpi.b  #$FF,d0
		bne.s   loc_00C362
		rts
loc_00C362:
		move.w  d0,d7
loc_00C364:
		move.b  (a0)+,d0
		bmi.s   loc_00C35A
		move.b  d0,d1
		andi.w  #$000F,d7
		andi.w  #$0070,d1
		or.w    d1,d7
		andi.w  #$000F,d0
		move.b  d0,d1
		lsl.w   #$08,d1
		or.w    d1,d7
		moveq.l #$08,d1
		sub.w   d0,d1
		bne.s   loc_00C38E
		move.b  (a0)+,d0
		add.w   d0,d0
		move.w  d7,$00(a1,d0.w)
		bra.s   loc_00C364
loc_00C38E:
		move.b  (a0)+,d0
		lsl.w   d1,d0
		add.w   d0,d0
		moveq.l #$01,d5
		lsl.w   d1,d5
		subq.w  #$0001,d5
		lea     $00(a1,d0.w),a1
loc_00C39E:
		move.w  d7,(a1)+
		dbf     d5,loc_00C39E
		lea     ($A000).w,a1
loc_00C3A8:
		bra.s   loc_00C364
