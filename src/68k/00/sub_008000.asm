; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008000: 008000-008092 (confirmed: executed in the CDL runs)

sub_008000:
		move.w  #$0000,d1
		bsr.w   sub_0062DA
		beq.w   sub_00814C
		move.w  #$0004,d2
		move.l  #$FFFF0000,d1
		btst.l  #$07,d0
		beq.s   loc_008026
		move.w  #$0008,d2
		move.l  #$00010000,d1
loc_008026:
		move.l  d1,$0020(a0)
		move.w  d2,$000E(a0)
		rts
loc_008030:
		subq.b  #$01,d0
		beq.w   loc_0080E6
		subq.b  #$01,d0
		beq.s   loc_0080A4
		move.w  #$001C,d2
		move.l  #$00040000,d3
		tst.b   d1
		bne.s   loc_008052
		move.w  #$0020,d2
		move.l  #$FFFC0000,d3
loc_008052:
		move.w  d2,$000E(a0)
		move.b  #$10,$0030(a0)
		move.b  #$00,$0010(a0)
		move.b  #$00,$0001(a0)
		move.l  #$00000000,$001C(a0)
		move.l  d3,$0020(a0)
		addi.w  #$FFF0,$0014(a0)
		bsr.w   sub_0062BC
		bsr.w   sub_008092
		jsr     (sub_00419A).l
		moveq.l #$B6,d7
		jsr     (sub_004AF2).l
		rts
