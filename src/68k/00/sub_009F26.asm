; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009F26: 009F26-009F30 (confirmed: executed in the CDL runs)

sub_009F26:
		moveq.l #$1D,d0
loc_009F28:
		bsr.s   sub_009F30
		dbf     d0,loc_009F28
		rts
