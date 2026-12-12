; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004606: 004606-004614 (confirmed: executed in the CDL runs)

sub_004606:
		clr.w   ($B198).w
		move.l  #$70000002,d7
		move.w  #$0DFF,d6
