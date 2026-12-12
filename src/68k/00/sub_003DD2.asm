; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003DD2: 003DD2-003E38 (confirmed: executed in the CDL runs)

sub_003DD2:
		move.w  $002A(a0),d1
		beq.s   loc_003E36
		mulu.w  #$0030,d1
		add.w   d1,d0
		lea     data_003E38-$30(pc,d0.w),a1
		lea     $0080(a0),a6
		tst.b   (a1)+
		bne.s   loc_003DEE
		tst.b   (a6)
		bne.s   loc_003E36
loc_003DEE:
		move.b  (a1)+,(a6)
		move.w  (a1)+,d0
		move.w  d0,$0026(a6)
		add.w   $0014(a0),d0
		move.w  d0,$0014(a6)
		move.w  (a1)+,d0
		move.b  $0025(a0),$0025(a6)
		btst.b  #$00,$0025(a0)
		beq.s   loc_003E10
		neg.l   d0
loc_003E10:
		move.w  d0,$0028(a6)
		add.w   $0018(a0),d0
		move.w  d0,$0018(a6)
		move.b  (a1)+,$0033(a6)
		clr.l   $001C(a6)
		clr.l   $0020(a6)
		clr.b   $0002(a6)
		clr.b   $0010(a6)
		move.b  #$20,$0013(a6)
loc_003E36:
		rts
