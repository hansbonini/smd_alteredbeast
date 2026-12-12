; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002EEE: 002EEE-002F1A (confirmed: executed in the CDL runs)

sub_002EEE:
		clr.l   $001C(a0)
		moveq.l #$38,d0
		jsr     sub_003CD8(pc)
		subq.b  #$01,$0032(a0)
		bne.s   loc_002F18
		btst.b  #$03,$0002(a0)
		bne.s   loc_002F12
		move.b  #$18,$0024(a0)
		moveq.l #$3C,d0
		jmp     sub_003C9A(pc)
loc_002F12:
		move.b  #$11,$0024(a0)
loc_002F18:
		rts
