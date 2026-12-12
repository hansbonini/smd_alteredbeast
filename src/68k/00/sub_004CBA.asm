; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004CBA: 004CBA-004CDE (confirmed: executed in the CDL runs)

sub_004CBA:
		move.w  ($B14C).w,d7
		andi.w  #$00FE,d7
		lea     ($B700).w,a6
		movea.w $00(a6,d7.w),a6
		addq.b  #$02,d7
		cmp.w   ($B14E).w,d7
		beq.s   loc_004CD8
		move.w  d7,($B14C).w
		rts
loc_004CD8:
		lea     ($E3C0).w,a6
		rts
