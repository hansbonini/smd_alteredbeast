; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001180: 001180-0011E4 (traced: reached by the static sweep)

sub_001180:
		subq.w  #$0001,$0034(a0)
		beq.s   loc_001188
		rts
loc_001188:
		cmpi.b  #$04,$0033(a0)
		beq.s   loc_0011B4
		jsr     sub_004CBA(pc)
		move.b  #$28,$0000(a6)
		addq.b  #$01,$0033(a0)
		cmpi.b  #$03,$0038(a0)
		bne.s   loc_0011AC
		bset.b  #$01,$002F(a6)
loc_0011AC:
		move.w  #$0004,$0034(a0)
		rts
loc_0011B4:
		addq.b  #$01,$0038(a0)
		cmpi.b  #$04,$0038(a0)
		bne.s   loc_0011C6
		move.b  #$00,$0038(a0)
loc_0011C6:
		moveq.l #$00,d0
		move.w  ($FE04).w,d0
		lsl.w   #$05,d0
		move.w  #$0120,d1
		sub.w   d0,d1
		move.w  d1,$0034(a0)
		move.b  #$00,$0033(a0)
		neg.b   $0039(a0)
		rts
