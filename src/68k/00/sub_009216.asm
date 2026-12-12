; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009216: 009216-0092B6 (confirmed: executed in the CDL runs)

sub_009216:
		lea     ($00C00000).l,a5
		moveq.l #$00,d1
		move.l  #$6C000002,($00C00004).l
		move.w  d1,(a5)
		move.w  d1,(a5)
		rts
loc_00922E:
		ori.w   #$0700,sr
		bsr.w   sub_0046E4
		bsr.w   sub_00A86E
		move.l  #$40200000,($00C00004).l
		lea     (Segard_059EE8).l,a0
		bsr.w   sub_0046F4
		lea     (Palette_009D7A).l,a6
		bsr.w   sub_0047B0
		moveq.l #$00,d0
		move.w  ($FE14).w,d0
		lsl.w   #$02,d0
		lea     (PortraitMapTable).l,a1
		adda.l  d0,a1
		movea.l (a1),a0
		lea     ($A000).w,a3
		jsr     sub_004B6E(pc)
		move.l  #$439A0003,d7
		move.w  #$000E,d6
		move.w  #$000E,d5
		lea     ($A000).w,a6
		jsr     sub_0046BA(pc)
		lea     (Palette_009CDC).l,a6
		bsr.w   sub_0047B0
		cmpi.w  #$0004,($FE14).w
		beq.s   loc_0092A0
		moveq.l #$89,d7
		bsr.w   sub_004AC6
loc_0092A0:
		andi.w  #$F8FF,sr
		move.w  #$0240,($B60E).w
		move.b  #$70,($B611).w
		bsr.w   sub_0046DC
		rts
