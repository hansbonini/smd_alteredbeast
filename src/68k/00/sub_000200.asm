; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000200: 000200-00020C (traced: reached by the static sweep)

sub_000200:
		move.w  #$0100,($00A11100).l
		nop
		rte
