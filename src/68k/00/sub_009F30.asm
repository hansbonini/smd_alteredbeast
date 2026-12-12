; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009F30: 009F30-009F3E (confirmed: executed in the CDL runs)

sub_009F30:
		btst.b  #$03,(a6)
		bne.s   sub_009F30
loc_009F36:
		btst.b  #$03,(a6)
		beq.s   loc_009F36
		rts
