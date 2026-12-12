; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B46E: 00B46E-00B492 (confirmed: executed in the CDL runs)

sub_00B46E:
		lea     ($00FF1000).l,a3
		bsr.w   sub_004B6E
		move.l  a5,-(a7)
		move.l  #$60000003,d7
		move.w  #$0700,d6
		lea     ($00FF1000).l,a6
		jsr     ($F214).w
		movea.l (a7)+,a5
		rts
