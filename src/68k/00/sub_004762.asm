; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004762: 004762-0047B0 (confirmed: executed in the CDL runs)

sub_004762:
		moveq.l #$00,d0
		moveq.l #$00,d2
		move.b  (a0)+,d2
		beq.s   loc_00479A
		bmi.s   loc_00475A
		subq.w  #$0001,d2
loc_00476E:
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
loc_004784:
		lsl.l   #$01,d4
		bcc.s   loc_00478A
		move.b  d3,(a2)
loc_00478A:
		addq.w  #$0001,a2
		dbf     d7,loc_004784
		dbf     d2,loc_00476E
		moveq.l #$FF,d1
		eor.l   d0,d1
		beq.s   loc_0047AA
loc_00479A:
		moveq.l #$1F,d7
loc_00479C:
		add.l   d0,d0
		bcs.s   loc_0047A2
		move.b  (a0)+,(a4)
loc_0047A2:
		addq.w  #$0001,a4
		dbf     d7,loc_00479C
		bra.s   sub_004762
loc_0047AA:
		lea     $0020(a4),a4
		bra.s   sub_004762
