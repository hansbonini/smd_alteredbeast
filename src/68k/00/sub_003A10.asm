; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003A10: 003A10-003A2A (confirmed: executed in the CDL runs)

sub_003A10:
		cmpi.w  #$0150,$0018(a0)
		bls.w   loc_0031EE
		move.b  #$1E,$0024(a0)
		move.l  #$FFFBC000,$001C(a0)
		rts
