; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C29C: 00C29C-00C2AE (confirmed: executed in the CDL runs)

sub_00C29C:
		movem.l d0-d7/a0-a1/a3-a5,-(a7)
		lea     (sub_00C328).l,a3
		lea     ($00C00000).l,a4
		bra.s   sub_00C2B8
