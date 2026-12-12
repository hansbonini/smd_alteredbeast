; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008E40: 008E40-008EA0 (confirmed: executed in the CDL runs)

sub_008E40:
		movea.l ($B606).w,a1
		tst.b   $0001(a1)
		bne.s   loc_008E4C
		rts
loc_008E4C:
		moveq.l #$02,d0
		tst.b   $0010(a0)
		beq.s   loc_008E56
		moveq.l #$06,d0
loc_008E56:
		adda.l  d0,a1
		movea.l (a1),a6
		jsr     sub_0047B6(pc)
		clr.w   ($B080).w
		bset.b  #$00,($B14A).w
		rts
loc_008E6A:
		move.w  #$00F0,$0018(a0)
		move.w  #$00D0,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.b  #$04,$0012(a0)
		move.b  #$04,$0011(a0)
		move.b  #$20,$0031(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0000,$000E(a0)
		jmp     (sub_00419A).l
