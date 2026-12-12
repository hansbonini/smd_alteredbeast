; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00253A: 00253A-0025E0 (confirmed: executed in the CDL runs)

sub_00253A:
		moveq.l #$00,d0
		move.b  $0005(a3),d0
		lsl.w   #$03,d0
		lea     data_002676(pc),a4
		adda.l  d0,a4
		moveq.l #$00,d0
		move.b  $0004(a0),d0
		lsl.w   #$03,d0
		lea     data_002676(pc),a5
		adda.l  d0,a5
		move.w  $0018(a0),d0
		add.w   (a5)+,d0
		move.w  $0018(a3),d1
		add.w   (a4),d1
		move.w  d1,d5
		add.w   $0002(a4),d1
		cmp.w   d1,d0
		bcc.s   loc_00259A
		add.w   (a5)+,d0
		cmp.w   d5,d0
		bcs.s   loc_00259A
		move.w  $0014(a0),d0
		add.w   (a5)+,d0
		move.w  $0014(a3),d1
		add.w   $0004(a4),d1
		move.w  d1,d5
		add.w   $0006(a4),d1
		cmp.w   d1,d0
		bcc.s   loc_00259A
		add.w   (a5)+,d0
		cmp.w   d5,d0
		bcs.s   loc_00259A
		bset.b  #$04,$0002(a3)
		bcc.w   loc_0024FA
loc_00259A:
		moveq.l #$00,d5
		moveq.l #$00,d0
		rts
loc_0025A0:
		moveq.l #$01,d4
		moveq.l #$00,d0
		move.b  $0004(a0),d0
		lea     -$0100(a0),a2
loc_0025AC:
		lsl.w   #$03,d0
		lea     data_002676(pc),a1
		adda.l  d0,a1
		move.w  $0018(a0),d0
		add.w   (a1)+,d0
		move.w  d0,d1
		add.w   (a1)+,d1
		move.w  $0014(a0),d2
		add.w   (a1)+,d2
		move.w  d2,d3
		add.w   (a1)+,d3
		move.w  d1,(a2)+
		move.w  d0,(a2)+
		move.w  d3,(a2)+
		move.w  d2,(a2)
		moveq.l #$00,d0
		move.b  $0005(a0),d0
		lea     -$00F8(a0),a2
		dbf     d4,loc_0025AC
		rts
