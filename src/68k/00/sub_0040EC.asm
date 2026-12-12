; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0040EC: 0040EC-004120 (confirmed: executed in the CDL runs)

sub_0040EC:
		move.l  $0020(a0),d0
		btst.b  #$00,$0002(a0)
		bne.s   loc_0040FC
		add.l   ($B210).w,d0
loc_0040FC:
		add.l   $0018(a0),d0
		cmpi.l  #$02400000,d0
		bhi.w   sub_004120
		move.l  d0,$0018(a0)
		rts
loc_004110:
		cmpi.b  #$01,(a0)
		bne.s   loc_004134
		nop
		nop
		nop
		bra.w   loc_004134
