; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C50E: 00C50E-00C598 (confirmed: executed in the CDL runs)

sub_00C50E:
		move.l  (a1)+,d0
		bmi.w   loc_00C516
loc_00C514:
		rts
loc_00C516:
		btst.b  #$02,($B200).w
		bne.w   loc_00C594
		add.l   d0,(a1)
		move.w  (a1),d1
		move.w  #$0140,d2
		cmp.w   d2,d1
		bcc.s   loc_00C538
		bset.b  #$02,($B200).w
		jsr     sub_00C598(pc)
		move.l  d0,(a2)
loc_00C538:
		addq.w  #$0004,a1
		move.l  (a1),d4
		move.l  d4,d2
		sub.l   d0,d4
		eor.l   d4,d2
		andi.l  #$03FFFFFF,d4
		move.l  d4,(a1)+
		move.w  (a1),d1
		sub.l   d0,(a1)
		move.w  (a1),d3
		eor.w   d3,d1
		btst.l  #$18,d2
		beq.s   loc_00C574
		move.w  ($B214).w,d2
		subi.w  #$01A1,d2
		bcs.s   loc_00C574
		swap    d4
		subi.w  #$0200,d4
		bcc.w   loc_00C570
		addi.w  #$0400,d4
loc_00C570:
		jsr     sub_00C5A8(pc)
loc_00C574:
		btst.l  #$04,d1
		beq.s   loc_00C514
		move.w  ($B218).w,d0
		subi.w  #$0210,d0
		bcc.s   loc_00C588
		addi.w  #$0400,d0
loc_00C588:
		move.w  ($B21C).w,d1
		subi.w  #$0010,d1
		jmp     loc_00C61C(pc)
loc_00C594:
		clr.l   (a2)
		rts
