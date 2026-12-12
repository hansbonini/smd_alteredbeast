; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0057B2: 0057B2-0057C8 (confirmed: executed in the CDL runs)

sub_0057B2:
		move.l  #$FFFE0000,$001C(a0)
		move.b  #$14,$0034(a0)
		move.b  #$02,$0001(a0)
		rts
