; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003390: 003390-0033D0 (confirmed: executed in the CDL runs)

sub_003390:
		jsr     sub_003C50(pc)
		jsr     sub_003BB6(pc)
		bcc.w   loc_003314
		tst.b   $0010(a0)
		beq.s   loc_0033A8
		moveq.l #$10,d0
		jmp     sub_003CA4(pc)
loc_0033A8:
		bset.b  #$05,$0025(a0)
		bne.s   loc_0033B6
		moveq.l #$08,d0
		bsr.w   sub_003DD2
loc_0033B6:
		subq.b  #$01,$0032(a0)
		beq.w   loc_0030CC
		bset.b  #$01,$0002(a0)
		move.w  $002A(a0),d0
		addq.w  #$0002,d0
		move.b  d0,$0033(a0)
		rts
