; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006E66: 006E66-006E78 (confirmed: executed in the CDL runs)

sub_006E66:
		move.w  #$0002,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
