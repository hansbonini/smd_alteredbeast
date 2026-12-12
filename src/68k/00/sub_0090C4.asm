; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0090C4: 0090C4-00912E (confirmed: executed in the CDL runs)

sub_0090C4:
		tst.b   $0032(a0)
		beq.s   loc_00912C
		subq.b  #$01,$0032(a0)
		bne.s   loc_00912C
		lea     (data_053162).l,a1
		moveq.l #$00,d0
		move.b  $0033(a0),d0
		adda.l  d0,a1
		cmpi.b  #$FF,(a1)
		beq.s   loc_00912C
		cmpi.b  #$FE,(a1)
		bne.s   loc_0090FE
		addi.w  #$0010,$0038(a0)
		move.w  $0038(a0),$0036(a0)
		move.w  #$00D0,$0034(a0)
		bra.s   loc_009122
loc_0090FE:
		cmpi.b  #$FD,(a1)
		beq.s   loc_00911E
		jsr     sub_004CBA(pc)
		move.b  #$2E,$0000(a6)
		move.b  (a1),$0010(a6)
		move.w  $0036(a0),$0014(a6)
		move.w  $0034(a0),$0018(a6)
loc_00911E:
		addq.w  #$0008,$0034(a0)
loc_009122:
		addq.b  #$01,$0033(a0)
		move.b  #$03,$0032(a0)
loc_00912C:
		rts
