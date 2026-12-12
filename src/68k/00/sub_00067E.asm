; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00067E: 00067E-000696 (confirmed: executed in the CDL runs)

sub_00067E:
		movem.w d0-d1,-(a7)
		jsr     sub_00063A(pc)
		movem.w (a7)+,d0-d1
		bcs.s   loc_000694
		add.w   d2,d0
		moveq.l #$10,d2
		dbf     d3,sub_00067E
loc_000694:
		rts
