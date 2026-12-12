; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009B32: 009B32-009B4C (confirmed: executed in the CDL runs)

sub_009B32:
		lea     ($00C00000).l,a5
		move.w  ($B616).w,d1
		move.l  #$6C000002,($00C00004).l
		move.w  d1,(a5)
		move.w  d1,(a5)
		rts
