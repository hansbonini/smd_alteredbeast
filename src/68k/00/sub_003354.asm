; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003354: 003354-003390 (confirmed: executed in the CDL runs)

sub_003354:
		jsr     sub_003C50(pc)
		cmpi.w  #$0006,$002A(a0)
		beq.s   loc_003366
		jsr     sub_003BB6(pc)
		bcc.s   loc_003314
loc_003366:
		tst.b   $0010(a0)
		beq.s   loc_003372
		moveq.l #$0C,d0
		jmp     sub_003CA4(pc)
loc_003372:
		bset.b  #$05,$0025(a0)
		bne.s   loc_003380
		moveq.l #$00,d0
		bsr.w   sub_003DD2
loc_003380:
		subq.b  #$01,$0032(a0)
		beq.w   loc_0030CC
		bset.b  #$01,$0002(a0)
		rts
