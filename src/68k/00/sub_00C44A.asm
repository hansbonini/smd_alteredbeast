; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C44A: 00C44A-00C50E (confirmed: executed in the CDL runs)

sub_00C44A:
		move.w  ($B214).w,d0
		addi.w  #$0060,d0
		move.w  ($B218).w,d1
		moveq.l #$03,d5
loc_00C458:
		tst.w   d0
		bmi.s   loc_00C474
		cmp.w   ($B206).w,d0
		bcc.w   loc_00C474
		move.w  d0,d2
		move.w  d1,d4
		movem.w d0-d1/d5,-(a7)
		jsr     sub_00C5A8(pc)
		movem.w (a7)+,d0-d1/d5
loc_00C474:
		subi.w  #$0100,d0
		addi.w  #$0100,d1
		dbf     d5,loc_00C458
		lea     ($00FF0000).l,a4
		lea     ($00FF2000).l,a3
		lea     ($B218).w,a6
		movea.l ($B164).w,a5
		move.w  ($B21C).w,d3
		neg.w   d3
		asr.w   #$04,d3
		andi.w  #$001F,d3
		moveq.l #$1F,d6
		sub.w   d3,d6
		move.w  (a6),d1
		asr.w   #$04,d1
		add.w   d1,d3
		lea     $00(a3,d3.w),a3
		moveq.l #$0D,d0
loc_00C4B0:
		move.w  d6,d2
		moveq.l #$1F,d3
loc_00C4B4:
		moveq.l #$00,d4
		move.b  (a3)+,d4
		asl.w   #$03,d4
		lea     $00(a5,d4.w),a6
		move.l  (a6)+,d4
		move.l  (a6),d5
		move.l  d5,$0080(a4)
		move.l  d4,(a4)+
		dbf     d2,loc_00C4D0
		lea     -$0020(a3),a3
loc_00C4D0:
		dbf     d3,loc_00C4B4
		lea     $0040(a3),a3
		lea     $0080(a4),a4
		dbf     d0,loc_00C4B0
		rts
loc_00C4E2:
		lea     ($B210).w,a1
		movea.l a1,a2
		jsr     sub_00C50E(pc)
		btst.b  #$02,($B200).w
		bne.s   loc_00C514
		move.l  ($B230).w,d0
		add.l   d0,($B234).w
		move.l  ($B250).w,d0
		add.l   d0,($B254).w
		move.l  ($B258).w,d0
		add.l   d0,($B25C).w
		rts
