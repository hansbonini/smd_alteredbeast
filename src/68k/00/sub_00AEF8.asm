; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AEF8: 00AEF8-00AF0C (confirmed: executed in the CDL runs)

sub_00AEF8:
		tst.w   ($B198).w
		beq.s   loc_00AF06
		move.w  #$9299,($00C00004).l
loc_00AF06:
		movem.l (a7)+,d0/a0
		rte
