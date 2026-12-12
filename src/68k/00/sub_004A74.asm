; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004A74: 004A74-004A82 (confirmed: executed in the CDL runs)

sub_004A74:
		move.w  #$0001,($FE1E).w
		move.w  #$8001,($FE1A).w
		rts
