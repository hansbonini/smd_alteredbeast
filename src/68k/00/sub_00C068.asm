; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C068: 00C068-00C0EE (confirmed: executed in the CDL runs)

sub_00C068:
		lea     Text_00C12C(pc),a6
		move.w  ($B192).w,d0
		bsr.s   sub_00C0EE
		move.w  ($FE16).w,d6
		addq.w  #$0001,d6
		jsr     sub_004B42(pc)
		move.l  #$443E0003,($00C00004).l
		move.w  d7,($00C00000).l
		lea     Text_00C136(pc),a6
		bsr.s   sub_00C0EE
		move.w  ($FE04).w,d6
		asl.w   #$03,d6
		lea     LevelNames(pc,d6.w),a6
		move.w  ($B106).w,d6
		move.l  #$46320003,d7
		jsr     sub_0047F6(pc)
		lea     Text_00C140(pc),a6
		bsr.s   sub_00C0EE
		move.w  d0,-(a7)
		lea     data_00C11E(pc),a0
		moveq.l #$00,d0
		move.b  ($FE07).w,d0
		lea     ($00C00000).l,a5
		jsr     sub_00B230(pc)
		move.w  #$0100,($B800).w
		move.w  (a7)+,d0
		lea     Text_00C14A(pc),a6
		bsr.s   sub_00C0EE
		move.b  ($FE06).w,d6
		jsr     sub_004B42(pc)
		move.l  #$4A3E0003,($00C00004).l
		move.w  d7,($00C00000).l
		rts
