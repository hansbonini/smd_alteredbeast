; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0003CE: 0003CE-00041A (confirmed: executed in the CDL runs)

sub_0003CE:
		bset.b  #$07,$0002(a0)
		beq.s   loc_00039A
		btst.b  #$02,$0002(a0)
		bne.s   loc_00040C
		move.w  $0018(a0),d0
		subi.w  #$0070,d0
		cmpi.w  #$0160,d0
		bhi.w   sub_004120
		btst.b  #$04,$0002(a0)
		bne.s   loc_0003FC
		moveq.l #$18,d0
		jmp     sub_00023E(pc)
loc_0003FC:
		bset.b  #$02,$0002(a0)
		clr.l   $0020(a0)
		moveq.l #$1C,d0
		jmp     sub_000234(pc)
loc_00040C:
		tst.b   $0010(a0)
		beq.w   sub_004120
		moveq.l #$1C,d0
		jmp     sub_00023E(pc)
