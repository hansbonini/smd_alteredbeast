; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005C22: 005C22-005C88 (confirmed: executed in the CDL runs)

sub_005C22:
		bset.b  #$07,$0002(a0)
		beq.s   loc_005C60
		cmpi.w  #$0068,$0018(a0)
		bls.w   sub_004120
		tst.b   $002B(a0)
		bne.w   sub_00823C
		tst.b   $0034(a0)
		beq.s   loc_005C48
		subq.b  #$01,$0034(a0)
		rts
loc_005C48:
		bsr.w   sub_00224C
		bne.s   loc_005C50
		rts
loc_005C50:
		cmpi.b  #$03,d0
		beq.w   sub_00823C
		bclr.b  #$05,$0002(a1)
		rts
loc_005C60:
		bsr.w   sub_0062BC
		move.b  #$60,$0013(a0)
		move.l  #Anim_0402AA,$000a(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		move.b  #$01,$0028(a0)
		bra.w   sub_00419A
