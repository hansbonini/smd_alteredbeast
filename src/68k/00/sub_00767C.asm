; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00767C: 00767C-00769E (confirmed: executed in the CDL runs)

sub_00767C:
		subq.b  #$01,$003A(a0)
		beq.s   loc_007684
		rts
loc_007684:
		move.b  $0037(a0),$0001(a0)
		move.l  #$00000000,$0020(a0)
		cmpi.b  #$01,$0001(a0)
		beq.w   loc_007816
		rts
