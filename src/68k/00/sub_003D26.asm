; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003D26: 003D26-003D30 (confirmed: executed in the CDL runs)

sub_003D26:
		btst.b  #$00,$0025(a0)
		beq.w   sub_003DB0
