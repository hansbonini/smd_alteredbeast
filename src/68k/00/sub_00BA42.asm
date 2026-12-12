; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BA42: 00BA42-00BA58 (confirmed: executed in the CDL runs)

sub_00BA42:
		move.w  #$0008,($B282).w
		lea     Palettes_00BD1A(pc),a6
		move.w  ($B280).w,d0
		lea     $00(a6,d0.w),a6
		jmp     sub_0047B0(pc)
