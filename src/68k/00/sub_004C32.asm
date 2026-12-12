; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004C32: 004C32-004C66 (confirmed: executed in the CDL runs)

sub_004C32:
		lea     ($B125).w,a6
loc_004C36:
		btst.b  #$07,($B104).w
		bne.s   loc_004C64
		bset.b  #$00,($B15C).w
		move.w  #$0004,ccr
		lea     data_004C68(pc,d7.w),a5
		abcd.b  -(a5),-(a6)
		abcd.b  -(a5),-(a6)
		lea     (data_004C68).l,a5
		abcd.b  -(a5),-(a6)
		move.l  (a6),d7
		cmp.l   ($FE00).w,d7
		bls.s   loc_004C64
		move.l  d7,($FE00).w
loc_004C64:
		rts
