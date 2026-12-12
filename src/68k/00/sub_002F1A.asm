; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002F1A: 002F1A-002F4E (confirmed: executed in the CDL runs)

sub_002F1A:
		moveq.l #$3C,d0
		jsr     sub_003CA4(pc)
		tst.b   $0010(a0)
		beq.w   sub_0030C6
		rts
loc_002F2A:
		clr.b   -$00F0(a0)
		clr.l   $001C(a0)
		bset.b  #$06,$0003(a0)
		bne.s   loc_002F46
		move.b  #$0F,$0032(a0)
		moveq.l #$03,d7
		jmp     sub_004A82(pc)
loc_002F46:
		subq.b  #$01,$0032(a0)
		beq.s   sub_002F4E
		rts
