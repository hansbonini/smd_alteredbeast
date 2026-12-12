; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00480A: 00480A-004824 (confirmed: executed in the CDL runs)

sub_00480A:
		move.l  #sub_00A76A,($b100).w
		bclr.b  #$04,($B10B).w
		move.w  ($B10A).w,d0
		move.w  d0,($00C00004).l
		rts
