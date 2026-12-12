; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004E1A: 004E1A-004E30 (confirmed: executed in the CDL runs)

sub_004E1A:
		bra.w   sub_004EFA
sub_004E1E:
		subq.b  #$01,$0036(a0)
		beq.s   loc_004E26
		rts
loc_004E26:
		move.b  #$00,$0035(a0)
		bra.w   loc_006054
