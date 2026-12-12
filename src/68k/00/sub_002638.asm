; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002638: 002638-002676 (confirmed: executed in the CDL runs)

sub_002638:
		add.w   $0014(a0),d0
		add.w   $0018(a0),d1
		moveq.l #$00,d2
		move.b  $0004(a1),d2
		lsl.w   #$03,d2
		lea     data_002676(pc),a2
		adda.l  d2,a2
		move.w  $0018(a1),d2
		add.w   (a2)+,d2
		cmp.w   d2,d1
		bcs.s   loc_002672
		add.w   (a2)+,d2
		cmp.w   d2,d1
		bhi.s   loc_002672
		move.w  $0014(a1),d2
		add.w   (a2)+,d2
		cmp.w   d2,d0
		bcs.s   loc_002672
		add.w   (a2),d2
		cmp.w   d2,d0
		bhi.s   loc_002672
		moveq.l #$01,d0
		rts
loc_002672:
		moveq.l #$00,d0
		rts
