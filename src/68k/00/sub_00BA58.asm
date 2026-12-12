; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BA58: 00BA58-00BA82 (confirmed: executed in the CDL runs)

sub_00BA58:
		move.w  #$001E,($B282).w
		move.w  #$003C,($B150).w
		addq.b  #$04,($B152).w
		move.w  #$8230,($00C00004).l
		move.w  #$8407,($00C00004).l
		lea     (Palette_00BD5A).l,a6
		jmp     sub_0047B0(pc)
