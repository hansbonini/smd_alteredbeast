; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0097FC: 0097FC-0099E0 (confirmed: executed in the CDL runs)

sub_0097FC:
		tst.b   ($B619).w
		bne.s   loc_009834
		move.w  #$FFF0,d0
		move.w  #$FEC0,d1
		tst.b   ($B61A).w
		beq.s   loc_009818
		move.w  #$0010,d0
		move.w  #$0000,d1
loc_009818:
		add.w   d0,($B616).w
		cmp.w   ($B616).w,d1
		bne.s   loc_009834
		bclr.b  #$02,($B618).w
		move.b  #$01,($B619).w
		bchg.b  #$00,($B61A).w
loc_009834:
		rts
loc_009836:
		ori.w   #$0700,sr
		bsr.w   sub_00480A
		move.w  #$8B00,($00C00004).l
		move.w  #$9200,($00C00004).l
		bsr.w   sub_0046E4
		bsr.w   sub_00A86E
		clr.w   ($B800).w
		move.w  #$0005,($B802).w
		move.l  #$40000003,d7
		move.w  #$0DFF,d6
		jsr     sub_004614(pc)
		move.l  #$60000003,d7
		move.w  #$0DFF,d6
		jsr     sub_004614(pc)
		move.w  #$9003,($00C00004).l
		move.l  #$6A000000,($00C00004).l
		lea     (Segard_060B66).l,a0
		bsr.w   sub_0046F4
		move.l  #$40200000,($00C00004).l
		lea     (Segard_060280).l,a0
		bsr.w   sub_0046F4
		lea     (Palette_009D9C).l,a6
		bsr.w   sub_0047B0
		lea     (Palette_009DB0).l,a6
		bsr.w   sub_0047B0
		lea     (Palette_009DC2).l,a6
		bsr.w   sub_0047B0
		lea     (Palette_009DD6).l,a6
		bsr.w   sub_0047B0
		lea     (Segamap_05FF1C).l,a0
		lea     ($A000).w,a3
		jsr     sub_004B6E(pc)
		move.l  #$45000003,d7
		move.w  #$0013,d6
		move.w  #$0011,d5
		lea     ($A000).w,a6
		bsr.w   sub_009B4C
		lea     (Segamap_060054).l,a0
		lea     ($A000).w,a3
		jsr     sub_004B6E(pc)
		move.l  #$45280003,d7
		move.w  #$0013,d6
		move.w  #$0011,d5
		lea     ($A000).w,a6
		bsr.w   sub_009B4C
		lea     (Segamap_05FDC8).l,a0
		lea     ($A000).w,a3
		jsr     sub_004B6E(pc)
		move.l  #$45500003,d7
		move.w  #$0013,d6
		move.w  #$0011,d5
		lea     ($A000).w,a6
		jsr     sub_009B4C(pc)
		lea     (Segamap_05FE60).l,a0
		lea     ($A000).w,a3
		jsr     sub_004B6E(pc)
		move.l  #$45780003,d7
		move.w  #$0013,d6
		move.w  #$0011,d5
		lea     ($A000).w,a6
		jsr     sub_009B4C(pc)
		lea     (data_060272).l,a0
		lea     ($A000).w,a3
		jsr     sub_004B6E(pc)
		move.l  #$681A0003,d7
		move.w  #$0015,d6
		move.w  #$000C,d5
		lea     ($A000).w,a6
		jsr     sub_009B4C(pc)
		lea     (data_060272).l,a0
		lea     ($A000).w,a3
		jsr     sub_004B6E(pc)
		move.l  #$68600003,d7
		move.w  #$0015,d6
		move.w  #$000C,d5
		lea     ($A000).w,a6
		jsr     sub_009B4C(pc)
		move.w  #$E340,($B176).w
		move.b  #$37,($E340).w
		move.w  #$0000,($B616).w
		move.l  #$00000000,($B61A).w
		ori.b   #$01,($B618).w
		move.b  #$01,($B619).w
		andi.w  #$F8FF,sr
		bsr.w   sub_009B32
		bsr.w   sub_0046DC
		rts
