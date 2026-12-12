; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004B1A: 004B1A-004B42 (confirmed: executed in the CDL runs)

sub_004B1A:
		tst.l   ($FE1A).w
		bne.s   loc_004B40
		move.w  #$0100,($00A11100).l
loc_004B28:
		btst.b  #$00,($00A11100).l
		bne.s   loc_004B28
		move.b  d7,($00A01D05).l
		move.w  #$0000,($00A11100).l
loc_004B40:
		rts
