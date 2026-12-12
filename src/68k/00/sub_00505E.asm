; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00505E: 00505E-0050BA (confirmed: executed in the CDL runs)

sub_00505E:
		tst.b   $002B(a0)
		bne.s   loc_005080
		move.b  $002A(a0),d1
		bne.s   loc_005072
		bsr.w   sub_00224C
		bne.s   loc_00508E
		rts
loc_005072:
		subq.b  #$01,$0032(a0)
		beq.s   loc_005080
		bsr.w   sub_00224C
		bne.s   loc_00508E
		rts
loc_005080:
		move.b  #$31,$0030(a0)
		move.b  #$04,$0001(a0)
		rts
loc_00508E:
		cmpi.b  #$02,$002A(a0)
		beq.s   loc_00509C
		move.b  #$00,$002A(a0)
loc_00509C:
		cmpi.b  #$03,d0
		beq.w   loc_008244
		cmpi.b  #$02,d0
		beq.s   loc_0050B2
		bclr.b  #$05,$0002(a1)
		rts
loc_0050B2:
		move.b  #$01,$0033(a0)
		bra.s   loc_005080
