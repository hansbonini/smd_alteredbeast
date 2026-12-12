; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008DC8: 008DC8-008E40 (confirmed: executed in the CDL runs)

sub_008DC8:
		bset.b  #$07,$0002(a0)
		beq.w   loc_008E6A
		btst.b  #$01,$0032(a0)
		bne.w   loc_008E2E
		subq.b  #$01,$0031(a0)
		bne.s   loc_008E26
		move.b  #$20,$0031(a0)
		move.w  ($B174).w,d0
		andi.w  #$000F,d0
		tst.w   d0
		beq.s   loc_008E08
loc_008DF4:
		move.b  #$60,$0031(a0)
		move.b  #$01,$0010(a0)
		bset.b  #$01,$0032(a0)
		bra.s   loc_008E26
loc_008E08:
		addq.w  #$0004,$000E(a0)
		addq.b  #$01,$0030(a0)
		cmpi.b  #$02,$0030(a0)
		bne.s   loc_008E20
		move.w  #$00C5,$0014(a0)
		bra.s   loc_008DF4
loc_008E20:
		move.b  #$00,$0010(a0)
loc_008E26:
		bsr.w   sub_008E40
		bra.w   sub_00419A
loc_008E2E:
		subq.b  #$01,$0031(a0)
		beq.s   loc_008E36
		rts
loc_008E36:
		bset.b  #$02,($B605).w
		bra.w   sub_004120
