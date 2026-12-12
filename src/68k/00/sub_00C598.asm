; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C598: 00C598-00C5A8 (confirmed: executed in the CDL runs)

sub_00C598:
		swap    d2
		move.w  #$0000,d2
		move.l  (a1),d4
		move.l  d2,(a1)
		sub.l   d2,d4
		sub.l   d4,d0
		rts
