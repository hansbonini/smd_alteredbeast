; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0062DA: 0062DA-00637C (confirmed: executed in the CDL runs)

sub_0062DA:
		moveq.l #$01,d0
		move.w  ($D014).w,d4
		move.w  ($D018).w,d6
		move.w  ($D054).w,d5
		move.w  ($D058).w,d7
		lea     ($D000).w,a1
		btst.b  #$00,($D003).w
		bne.s   loc_00631A
		cmpi.w  #$0050,d6
		bcs.s   loc_00631A
		cmpi.w  #$01F0,d6
		bcc.s   loc_00631A
		btst.b  #$00,($D043).w
		bne.s   loc_006340
		cmpi.w  #$0050,d7
		bcs.s   loc_006340
		cmpi.w  #$01F0,d7
		bcc.s   loc_006340
		bra.s   loc_006330
loc_00631A:
		btst.b  #$00,($D043).w
		bne.s   loc_006356
		cmpi.w  #$0050,d7
		bcs.s   loc_006356
		cmpi.w  #$01F0,d7
		bcc.s   loc_006356
		bra.s   loc_006334
loc_006330:
		cmp.w   d4,d5
		bcs.s   loc_006340
loc_006334:
		move.w  d5,d4
		move.b  #$02,d0
		move.w  d7,d6
		lea     ($D040).w,a1
loc_006340:
		move.w  $0014(a0),d5
		addi.w  #$0010,d5
		cmp.w   d4,d5
		bcs.s   loc_006356
		subi.w  #$0020,d5
		cmp.w   d4,d5
		bcc.s   loc_006356
		bra.s   loc_00635A
loc_006356:
		moveq.l #$00,d0
		rts
loc_00635A:
		move.w  $0018(a0),d5
		sub.w   d6,d5
		btst.l  #$0F,d5
		beq.s   loc_00636C
		bset.l  #$07,d0
		neg.w   d5
loc_00636C:
		move.w  d1,d1
		beq.s   loc_006378
		sub.w   d1,d5
		bcs.s   loc_006378
		moveq.l #$00,d0
		rts
loc_006378:
		move.w  d0,d0
		rts
