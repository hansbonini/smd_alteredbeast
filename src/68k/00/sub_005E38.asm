; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005E38: 005E38-005EA6 (confirmed: executed in the CDL runs)

sub_005E38:
		bset.b  #$00,$0036(a0)
		beq.s   loc_005E88
		subq.b  #$01,$0038(a0)
		bne.s   loc_005E50
		move.b  #$0A,$0038(a0)
		bsr.w   sub_005EA6
loc_005E50:
		btst.b  #$01,$0036(a0)
		bne.s   loc_005E5C
		bsr.w   sub_00623A
loc_005E5C:
		btst.b  #$02,$0036(a0)
		bne.s   loc_005E6C
		cmpi.w  #$0110,$0014(a0)
		bcs.s   loc_005E86
loc_005E6C:
		move.b  #$02,$0001(a0)
		move.b  #$00,$0036(a0)
		move.l  #$00000000,$001C(a0)
		move.b  #$02,$0001(a0)
loc_005E86:
		rts
loc_005E88:
		move.l  #$FFFFF600,$0030(a0)
		move.w  #$2020,$0034(a0)
		move.l  #$0000A000,$001C(a0)
		move.b  #$01,$0038(a0)
		rts
