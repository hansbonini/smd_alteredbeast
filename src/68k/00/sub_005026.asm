; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005026: 005026-005036 (confirmed: executed in the CDL runs)

sub_005026:
		move.l  #$FFF80000,$001C(a0)
		move.b  #$02,$0001(a0)
		rts
