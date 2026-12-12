; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009DEA: 009DEA-009F0A (confirmed: executed in the CDL runs)

sub_009DEA:
		move.w  #$2700,sr
		lea     ($00C00000).l,a0
		lea     ($00C00004).l,a1
		lea     ($00A10003).l,a5
		move.w  (a1),d0
		lea     (data_009F46).l,a2
		moveq.l #$12,d0
loc_009E0A:
		move.w  (a2)+,(a1)
		dbf     d0,loc_009E0A
		move.b  #$40,$0006(a5)
		move.b  #$40,$0008(a5)
		move.l  #$40000010,(a1)
		moveq.l #$00,d0
		moveq.l #$1F,d1
		bsr.w   sub_009F3E
		move.l  #$C0000000,(a1)
		lea     (LogoPalette).l,a2
		moveq.l #$0F,d0
loc_009E38:
		move.w  (a2)+,(a0)
		dbf     d0,loc_009E38
		move.w  #$8F01,(a1)
		move.l  #$93FF94FF,(a1)
		move.w  #$9780,(a1)
		move.l  #$40000080,(a1)
		move.w  #$0000,(a0)
loc_009E56:
		btst.b  #$01,$0001(a1)
		bne.s   loc_009E56
		move.w  #$8F02,(a1)
		move.l  #$40000000,(a1)
		lea     (Tiles_009FB4).l,a2
		move.w  #$0187,d0
loc_009E72:
		move.l  (a2)+,(a0)
		dbf     d0,loc_009E72
		moveq.l #$0B,d5
		moveq.l #$03,d6
		moveq.l #$01,d4
		move.l  #$461C0003,d0
loc_009E84:
		move.w  d5,d7
		move.l  d0,(a1)
loc_009E88:
		move.w  d4,(a0)
		addq.w  #$0001,d4
		dbf     d7,loc_009E88
		addi.l  #$00800000,d0
		dbf     d6,loc_009E84
		link    a2,#$FFF0
		moveq.l #$F0,d0
		move.b  #$00,$00(a2,d0.w)
		addq.w  #$0001,d0
		moveq.l #$09,d1
		moveq.l #$26,d2
loc_009EAC:
		move.b  d2,$00(a2,d0.w)
		addq.w  #$0001,d0
		subq.b  #$02,d2
		dbf     d1,loc_009EAC
		lea     $0005(a0),a6
		move.w  #$8154,(a1)
		bsr.w   sub_009F30
		bsr.s   sub_009F26
		lea     (LogoCycle).l,a3
		moveq.l #$13,d7
		moveq.l #$00,d1
loc_009ED0:
		moveq.l #$F0,d0
		bsr.s   sub_009F30
		bsr.s   sub_009F0A
		bsr.s   sub_009F30
		bsr.s   sub_009F0A
		bsr.s   sub_009F30
		move.l  #$C0040000,(a1)
		moveq.l #$0A,d6
loc_009EE4:
		move.b  $00(a2,d0.w),d1
		addq.b  #$02,d1
		cmpi.b  #$28,d1
		bne.s   loc_009EF2
		clr.b   d1
loc_009EF2:
		move.b  d1,$00(a2,d0.w)
		addq.b  #$01,d0
		move.w  $00(a3,d1.w),(a0)
		dbf     d6,loc_009EE4
		dbf     d7,loc_009ED0
		bsr.s   sub_009F26
loc_009F06:
		unlk    a2
		rts
