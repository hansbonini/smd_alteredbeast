; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00368C: 00368C-0036D6 (confirmed: executed in the CDL runs)

sub_00368C:
		jsr     sub_003C50(pc)
		jsr     sub_003BB6(pc)
		bcc.w   loc_003314
		tst.b   $0010(a0)
		beq.s   loc_0036A4
		moveq.l #$1C,d0
		jmp     sub_003CA4(pc)
loc_0036A4:
		bset.b  #$05,$0025(a0)
		bne.s   loc_0036B2
		moveq.l #$28,d0
		bsr.w   sub_003DD2
loc_0036B2:
		bset.b  #$01,$0002(a0)
		subq.b  #$01,$0032(a0)
		beq.w   loc_0032E4
		rts
loc_0036C2:
		ori.w   #$0003,$0002(a0)
		move.b  #$1E,$0032(a0)
		move.b  #$0B,$0024(a0)
		rts
