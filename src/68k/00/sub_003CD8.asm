; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003CD8: 003CD8-003CE4 (confirmed: executed in the CDL runs)

sub_003CD8:
		bsr.s   sub_003CE4
		move.b  (a1)+,$002F(a0)
		move.l  a1,$0006(a0)
		rts
