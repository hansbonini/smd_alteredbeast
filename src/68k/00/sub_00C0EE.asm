; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C0EE: 00C0EE-00C106 (confirmed: executed in the CDL runs)

sub_00C0EE:
		move.w  #$0400,($B106).w
		tst.w   d0
		bne.s   loc_00C0FE
		move.w  #$2400,($B106).w
loc_00C0FE:
		jsr     sub_0047F0(pc)
		subq.w  #$0001,d0
		rts
