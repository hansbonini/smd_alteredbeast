; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004824: 004824-00483A (confirmed: executed in the CDL runs)

sub_004824:
		moveq.l #$40,d0
		move.b  d0,($00A10009).l
		move.b  d0,($00A1000B).l
		move.b  d0,($00A1000D).l
		rts
