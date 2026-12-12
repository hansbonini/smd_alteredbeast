; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AB86: 00AB86-00ABE0 (confirmed: executed in the CDL runs)

sub_00AB86:
		move.w  #$0080,($B626).w
		clr.w   ($FE14).w
		ori.b   #$C0,($B104).w
		jsr     sub_00ADA4(pc)
		clr.w   ($B800).w
		move.b  #$05,($B803).w
		clr.b   ($B15C).w
		bclr.b  #$07,($B104).w
		ori.w   #$0700,sr
		move.l  #$5C000000,($00C00004).l
		lea     (Segard_04B3A4).l,a0
		bsr.w   sub_0046F4
		lea     (Palette_00AD54).l,a6
		bsr.w   sub_0047B0
		lea     (Palette_00AD5C).l,a6
		bsr.w   sub_0047B0
		andi.w  #$F8FF,sr
		rts
