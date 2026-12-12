; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004AC6: 004AC6-004AF2 (confirmed: executed in the CDL runs)

sub_004AC6:
		tst.w   ($FE1A).w
		bne.s   loc_004AEC
		move.w  #$0100,($00A11100).l
loc_004AD4:
		btst.b  #$00,($00A11100).l
		bne.s   loc_004AD4
		move.b  d7,($00A01D03).l
		move.w  #$0000,($00A11100).l
loc_004AEC:
		move.b  d7,($FE20).w
		rts
