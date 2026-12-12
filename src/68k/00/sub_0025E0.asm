; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0025E0: 0025E0-002638 (confirmed: executed in the CDL runs)

sub_0025E0:
		moveq.l #$00,d0
		move.b  $0004(a0),d0
		lsl.w   #$03,d0
		lea     data_002676(pc),a2
		adda.l  d0,a2
		moveq.l #$00,d1
		move.b  $0004(a1),d1
		lsl.w   #$03,d1
		lea     data_002676(pc),a3
		adda.l  d1,a3
		move.w  $0018(a0),d0
		add.w   (a2)+,d0
		move.w  $0018(a1),d1
		add.w   (a3)+,d1
		move.w  d1,d2
		add.w   (a3)+,d2
		cmp.w   d2,d0
		bhi.s   loc_002634
		add.w   (a2)+,d0
		cmp.w   d1,d0
		bcs.s   loc_002634
		move.w  $0014(a0),d0
		add.w   (a2)+,d0
		move.w  $0014(a1),d1
		add.w   (a3)+,d1
		move.w  d1,d2
		add.w   (a3)+,d2
		cmp.w   d2,d0
		bhi.s   loc_002634
		add.w   (a2),d0
		cmp.w   d1,d0
		bcs.s   loc_002634
		moveq.l #$01,d0
		rts
loc_002634:
		moveq.l #$00,d0
		rts
