; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008712: 008712-00876A (confirmed: executed in the CDL runs)

sub_008712:
		bsr.w   sub_00419A
		jsr     (sub_00224C).l
		bne.w   loc_0088EA
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcc.w   loc_0088C8
		move.w  #$0040,d1
		bsr.w   sub_00637C
		bne.w   loc_0089CA
		move.w  #$0000,d1
		bsr.w   sub_00637C
		move.l  #$FFFF0000,d2
		move.w  #$0004,d3
		btst.l  #$07,d0
		beq.s   loc_008760
		move.l  #$00010000,d2
		move.w  #$0008,d3
loc_008760:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		rts
