; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0048C0: 0048C0-0048F2 (confirmed: executed in the CDL runs)

sub_0048C0:
		move.l  #$E2000000,($FE20).w
		tst.w   ($FE1A).w
		bne.s   sub_00491C
		move.w  #$0100,($00A11100).l
loc_0048D6:
		btst.b  #$00,($00A11100).l
		bne.s   loc_0048D6
		move.b  #$E2,($00A01D03).l
		move.w  #$0000,($00A11100).l
		rts
