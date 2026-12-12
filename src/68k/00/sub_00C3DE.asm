; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C3DE: 00C3DE-00C44A (confirmed: executed in the CDL runs)

sub_00C3DE:
		lea     ($B200).w,a2
		moveq.l #$1B,d0
loc_00C3E4:
		clr.l   (a2)+
		dbf     d0,loc_00C3E4
		lea     ($00FF2000).l,a2
		move.w  #$01FF,d0
loc_00C3F4:
		clr.l   (a2)+
		dbf     d0,loc_00C3F4
		lea     ($B160).w,a2
		move.l  (a1)+,(a2)+
		move.l  (a1)+,(a2)+
		move.w  (a1)+,d0
		move.w  d0,($B214).w
		move.w  d0,($B206).w
		move.w  #$00A0,d1
		sub.w   d0,d1
		andi.w  #$00FF,d1
		move.w  d1,($B218).w
		move.w  #$01A0,d1
		sub.w   d0,d1
		andi.w  #$01FF,d1
		move.w  d1,($B21C).w
		lea     ($B210).w,a2
		clr.b   ($B202).w
		jsr     sub_00C44A(pc)
		move.l  #$40000003,d7
		move.w  #$0700,d6
		lea     ($00FF0000).l,a6
		jsr     ($F214).w
		rts
