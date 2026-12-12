; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C5A8: 00C5A8-00C68E (confirmed: executed in the CDL runs)

sub_00C5A8:
		asr.w   #$06,d2
		andi.w  #$FFFC,d2
		andi.w  #$0300,d4
		asr.w   #$04,d4
		lea     ($00FF2000).l,a3
		movea.l ($B160).w,a4
		adda.w  d4,a3
		movea.l ($B160).w,a4
		movea.l $00(a4,d2.w),a4
		moveq.l #$0F,d3
loc_00C5CA:
		moveq.l #$00,d4
		move.b  (a4)+,d4
		subq.w  #$0001,d4
		bcs.s   loc_00C61A
		bclr.l  #$07,d4
		bne.s   loc_00C5EC
loc_00C5D8:
		move.b  (a4),(a3)+
		dbf     d3,loc_00C5E4
		moveq.l #$0F,d3
		lea     $0030(a3),a3
loc_00C5E4:
		dbf     d4,loc_00C5D8
		addq.w  #$0001,a4
		bra.s   loc_00C5CA
loc_00C5EC:
		bclr.l  #$06,d4
		bne.s   loc_00C604
loc_00C5F2:
		move.b  (a4)+,(a3)+
		dbf     d3,loc_00C5FE
		moveq.l #$0F,d3
		lea     $0030(a3),a3
loc_00C5FE:
		dbf     d4,loc_00C5F2
		bra.s   loc_00C5CA
loc_00C604:
		move.b  (a4)+,d5
loc_00C606:
		move.b  d5,(a3)+
		addq.b  #$01,d5
		dbf     d3,loc_00C614
		moveq.l #$0F,d3
		lea     $0030(a3),a3
loc_00C614:
		dbf     d4,loc_00C606
		bra.s   loc_00C5CA
loc_00C61A:
		rts
loc_00C61C:
		movem.l a0,-(a7)
		andi.w  #$01F0,d1
		asr.w   #$02,d1
		move.w  d1,($B260).w
		lea     ($00FF2000).l,a3
		lea     ($00FF0000).l,a4
		lea     ($F000).w,a5
		bset.b  #$00,($B203).w
		lea     $0038(a5),a6
		andi.w  #$03F0,d0
		asr.w   #$04,d0
		adda.w  d0,a3
		moveq.l #$0D,d7
		movea.l ($B164).w,a1
		adda.w  d1,a4
loc_00C654:
		moveq.l #$00,d4
		move.b  (a3),d4
		lea     $0040(a3),a3
		asl.w   #$03,d4
		lea     $00(a1,d4.w),a0
		move.w  (a0)+,(a5)+
		move.w  (a0)+,(a6)+
		move.w  (a0)+,(a5)+
		move.w  (a0),(a6)+
		dbf     d7,loc_00C654
		lea     ($F000).w,a5
		lea     $0038(a5),a6
		moveq.l #$1B,d7
loc_00C678:
		move.w  (a5)+,d0
		move.w  (a6)+,d1
		move.w  d0,(a4)+
		move.w  d1,(a4)
		lea     $007E(a4),a4
		dbf     d7,loc_00C678
		movem.l (a7)+,a0
		rts
