; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004AF2: 004AF2-004B1A (confirmed: executed in the CDL runs)

sub_004AF2:
		tst.l   ($FE1A).w
		bne.s   loc_004B18
		move.w  #$0100,($00A11100).l
loc_004B00:
		btst.b  #$00,($00A11100).l
		bne.s   loc_004B00
		move.b  d7,($00A01D06).l
		move.w  #$0000,($00A11100).l
loc_004B18:
		rts
