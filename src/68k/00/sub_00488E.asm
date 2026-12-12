; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00488E: 00488E-0048C0 (confirmed: executed in the CDL runs)

sub_00488E:
		move.b  ($FE20).w,d6
		tst.w   ($FE1A).w
		beq.s   loc_00489C
		bsr.w   sub_00491C
loc_00489C:
		move.w  #$0100,($00A11100).l
loc_0048A4:
		btst.b  #$00,($00A11100).l
		bne.s   loc_0048A4
		move.b  #$01,(a1)
		move.w  #$0000,($00A11100).l
		move.b  d6,($FE20).w
		rts
