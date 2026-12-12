; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003736: 003736-00377E (confirmed: executed in the CDL runs)

sub_003736:
		clr.l   $001C(a0)
		subq.b  #$01,$0032(a0)
		bne.s   loc_00374E
		btst.b  #$07,$0025(a0)
		beq.w   loc_0030CC
		bra.w   loc_003314
loc_00374E:
		btst.b  #$00,$0025(a0)
		beq.s   loc_00376A
		cmpi.w  #$00A8,$0018(a0)
		bls.w   loc_0030CC
		move.l  #$FFF90000,$0020(a0)
		rts
loc_00376A:
		cmpi.w  #$01A0,$0018(a0)
		bhi.w   loc_0030CC
		move.l  #$00070000,$0020(a0)
		rts
