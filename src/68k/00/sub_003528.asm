; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003528: 003528-003574 (confirmed: executed in the CDL runs)

sub_003528:
		subq.b  #$01,$0032(a0)
		bne.s   loc_00353C
		jsr     sub_003C7C(pc)
		move.b  #$05,$0024(a0)
		bra.w   sub_0033EA
loc_00353C:
		jsr     sub_003B46(pc)
		btst.b  #$07,$0025(a0)
		beq.w   loc_0030CC
		move.w  ($B190).w,d0
		btst.l  #$0A,d0
		beq.s   loc_00355C
		bset.b  #$00,$0025(a0)
		bra.s   loc_00356A
loc_00355C:
		btst.l  #$0B,d0
		bne.s   loc_003564
		rts
loc_003564:
		bclr.b  #$00,$0025(a0)
loc_00356A:
		jsr     sub_003D1C(pc)
		moveq.l #$28,d0
		jmp     sub_003CD8(pc)
