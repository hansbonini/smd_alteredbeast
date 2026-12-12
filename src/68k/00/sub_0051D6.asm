; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0051D6: 0051D6-0051EC (confirmed: executed in the CDL runs)

sub_0051D6:
		move.l  #$FFFC0000,$001C(a0)
		move.b  #$02,$0001(a0)
		move.b  #$08,$0031(a0)
		rts
