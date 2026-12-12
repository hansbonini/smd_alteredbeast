; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00421A: 00421A-00426C (confirmed: executed in the CDL runs)

sub_00421A:
		movea.w ($B156).w,a2
		movea.l $0006(a0),a1
		moveq.l #$00,d1
		move.b  (a1)+,d1
		move.b  (a1)+,$0004(a0)
		move.b  (a1)+,$0005(a0)
		movea.w ($B156).w,a2
		move.w  $0014(a0),d2
		move.w  $0018(a0),d3
loc_00423A:
		move.b  (a1)+,d0
		ext.w   d0
		add.w   d2,d0
		move.w  d0,(a2)+
		move.b  (a1)+,(a2)
		addq.w  #$0002,a2
		move.b  (a1)+,d0
		or.b    $0013(a0),d0
		move.b  d0,(a2)+
		move.b  (a1)+,d4
		addi.b  #$32,d4
		move.b  d4,(a2)+
		move.b  (a1)+,d0
		ext.w   d0
		add.w   d3,d0
		bne.s   loc_004260
		moveq.l #$01,d0
loc_004260:
		move.w  d0,(a2)+
		dbf     d1,loc_00423A
		move.w  a2,($B156).w
		rts
