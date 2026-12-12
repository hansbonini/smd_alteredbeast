; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000C46: 000C46-000CBC (traced: reached by the static sweep)

sub_000C46:
		bset.b  #$07,$0002(a0)
		beq.w   loc_000D4A
		move.b  ($E350).w,$0010(a0)
		jsr     sub_00419A(pc)
		cmpi.b  #$02,$0001(a0)
		beq.s   loc_000C80
		jsr     sub_0006C6(pc)
		btst.b  #$04,($B601).w
		bne.s   loc_000C7E
		jsr     (sub_000CBC).l
		bclr.b  #$00,$0031(a0)
		bne.w   loc_000D2C
loc_000C7E:
		rts
loc_000C80:
		bset.b  #$01,$0031(a0)
		bne.s   loc_000CB2
		move.w  #$0000,($B614).w
		move.l  #$00000000,($B600).w
		move.b  #$00,($B601).w
		move.b  #$00,($B605).w
		move.b  #$18,$0032(a0)
		move.w  #$0028,d1
		moveq.l #$00,d2
		bra.w   loc_0060DC
loc_000CB2:
		subq.b  #$01,$0032(a0)
		beq.s   loc_000CBA
		rts
loc_000CBA:
		rts
