; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BF3E: 00BF3E-00BF70 (confirmed: executed in the CDL runs)

sub_00BF3E:
		clr.w   ($B192).w
		moveq.l #$80,d0
		jsr     sub_00A81C(pc)
		ori.w   #$0700,sr
		bsr.w   sub_0046E4
		bsr.w   sub_00A86E
		move.w  #$9200,($00C00004).l
		move.w  #$0C00,($B0BE).w
		move.w  #$0ECA,($B0B4).w
		lea     Palette_00C26E(pc),a6
		jmp     sub_0047B0(pc)
