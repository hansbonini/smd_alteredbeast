; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0046F4: 0046F4-00475C (confirmed: executed in the CDL runs)

sub_0046F4:
		lea     ($F400).w,a4
		lea     ($00C00000).l,a5
loc_0046FE:
		moveq.l #$00,d0
		moveq.l #$00,d2
		move.b  (a0)+,d2
		beq.s   loc_004736
		bmi.s   loc_00475A
		subq.w  #$0001,d2
loc_00470A:
		movea.l a4,a2
		move.b  (a0)+,d3
		move.b  (a0)+,d4
		lsl.w   #$08,d4
		move.b  (a0)+,d4
		swap    d4
		move.b  (a0)+,d4
		lsl.w   #$08,d4
		move.b  (a0)+,d4
		or.l    d4,d0
		moveq.l #$1F,d7
loc_004720:
		lsl.l   #$01,d4
		bcc.s   loc_004726
		move.b  d3,(a2)
loc_004726:
		addq.w  #$0001,a2
		dbf     d7,loc_004720
		dbf     d2,loc_00470A
		moveq.l #$FF,d1
		eor.l   d0,d1
		beq.s   loc_004746
loc_004736:
		movea.l a4,a3
		moveq.l #$1F,d7
loc_00473A:
		add.l   d0,d0
		bcs.s   loc_004740
		move.b  (a0)+,(a3)
loc_004740:
		addq.w  #$0001,a3
		dbf     d7,loc_00473A
loc_004746:
		movea.l a4,a6
		move.l  (a6)+,(a5)
		move.l  (a6)+,(a5)
		move.l  (a6)+,(a5)
		move.l  (a6)+,(a5)
		move.l  (a6)+,(a5)
		move.l  (a6)+,(a5)
		move.l  (a6)+,(a5)
		move.l  (a6)+,(a5)
		bra.s   loc_0046FE
loc_00475A:
		rts
