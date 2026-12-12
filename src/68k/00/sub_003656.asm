; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003656: 003656-00368C (confirmed: executed in the CDL runs)

sub_003656:
		jsr     sub_003C50(pc)
		jsr     sub_003BB6(pc)
		bcc.w   loc_003314
		tst.b   $0010(a0)
		beq.s   loc_00366E
		moveq.l #$18,d0
		jmp     sub_003CA4(pc)
loc_00366E:
		bset.b  #$01,$0002(a0)
		bset.b  #$05,$0025(a0)
		bne.s   loc_003682
		moveq.l #$20,d0
		bsr.w   sub_003DD2
loc_003682:
		subq.b  #$01,$0032(a0)
		beq.w   loc_0032E4
		rts
