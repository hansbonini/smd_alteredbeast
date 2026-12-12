; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00735E: 00735E-007382 (confirmed: executed in the CDL runs)

sub_00735E:
		subq.b  #$01,$0031(a0)
		beq.s   loc_007366
		rts
loc_007366:
		move.b  #$01,$0031(a0)
		move.b  #$02,$0001(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$00,$0010(a0)
		rts
