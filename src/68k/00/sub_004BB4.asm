; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004BB4: 004BB4-004BF0 (confirmed: executed in the CDL runs)

sub_004BB4:
		tst.l   (a6)
		bne.s   loc_004BDA
		moveq.l #$00,d5
		move.l  d7,($00C00004).l
		move.l  d5,($00C00000).l
		move.l  d5,($00C00000).l
		move.l  d5,($00C00000).l
		move.w  d5,($00C00000).l
		bra.s   loc_004BE6
loc_004BDA:
		moveq.l #$02,d6
		bsr.s   sub_004BF0
		move.w  ($B108).w,($00C00000).l
loc_004BE6:
		move.w  ($B108).w,($00C00000).l
		rts
