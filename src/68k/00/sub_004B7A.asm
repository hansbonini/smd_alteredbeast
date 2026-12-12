; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004B7A: 004B7A-004BB4 (confirmed: executed in the CDL runs)

sub_004B7A:
		moveq.l #$00,d4
		move.b  (a0)+,d4
		subq.w  #$0001,d4
		bcs.s   loc_004BB2
		bclr.l  #$07,d4
		bne.s   loc_004B94
loc_004B88:
		move.b  (a0),(a3)
		addq.w  #$0002,a3
		dbf     d4,loc_004B88
		addq.w  #$0001,a0
		bra.s   sub_004B7A
loc_004B94:
		bclr.l  #$06,d4
		bne.s   loc_004BA4
loc_004B9A:
		move.b  (a0)+,(a3)
		addq.w  #$0002,a3
		dbf     d4,loc_004B9A
		bra.s   sub_004B7A
loc_004BA4:
		move.b  (a0)+,d7
loc_004BA6:
		move.b  d7,(a3)
		addq.b  #$01,d7
		addq.w  #$0002,a3
		dbf     d4,loc_004BA6
		bra.s   sub_004B7A
loc_004BB2:
		rts
