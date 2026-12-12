; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A8E8: 00A8E8-00A942 (confirmed: executed in the CDL runs)

sub_00A8E8:
		btst.b  #$07,($B104).w
		beq.s   loc_00A8F8
		move.b  ($0000).w,($B140).w
		rts
loc_00A8F8:
		ori.w   #$0700,sr
		move.w  #$0083,d7
		jsr     sub_004AC6(pc)
		move.w  ($FE14).w,($FE16).w
		move.l  #$4E000003,($00C00004).l
		lea     (Segard_07F4C6).l,a0
		jsr     sub_0046F4(pc)
		lea     (Palette_07F4BE).l,a6
		jsr     sub_0047B0(pc)
		lea     ($D080).w,a0
		jsr     (sub_004120).l
		move.b  #$39,(a0)
		bset.b  #$07,($B200).w
		andi.w  #$F8FF,sr
		rts
