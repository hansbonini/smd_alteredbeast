; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0008D2: 0008D2-000A48 (traced: reached by the static sweep)

sub_0008D2:
		bset.b  #$07,$0002(a0)
		beq.w   loc_000A10
		bsr.w   sub_000A48
		cmpi.b  #$02,$0001(a0)
		beq.w   loc_000920
		jsr     sub_0006C6(pc)
		btst.b  #$04,($B601).w
		bne.s   loc_00090E
		bsr.w   sub_000696
		cmpi.b  #$03,d0
		beq.w   loc_00092A
		cmpi.b  #$02,d0
		bne.s   loc_00090E
		bset.b  #$04,($B601).w
loc_00090E:
		tst.b   $0001(a0)
		beq.w   loc_0009E8
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_00095C
		rts
loc_000920:
		subq.b  #$01,$0034(a0)
		beq.s   loc_000928
		rts
loc_000928:
		rts
loc_00092A:
		move.b  #$02,$0001(a0)
		move.b  #$20,$0034(a0)
		move.l  #$00000000,($B600).w
		move.b  #$00,($B601).w
		move.b  #$00,($B605).w
		move.w  #$0000,($B614).w
		move.w  #$0050,d1
		move.w  #$FFC8,d2
		bra.w   loc_0060DC
loc_00095C:
		bset.b  #$00,$0030(a0)
		beq.s   loc_0009BE
		jsr     sub_00419A(pc)
		cmpi.b  #$01,$0010(a0)
		bne.s   loc_00099A
		cmpi.b  #$06,$0012(a0)
		bne.s   loc_00099A
		jsr     sub_004CBA(pc)
		move.b  #$25,$0000(a6)
		addq.b  #$01,$0033(a0)
		cmpi.b  #$24,$0033(a0)
		bne.s   loc_000994
		move.b  #$00,$0033(a0)
loc_000994:
		move.b  $0033(a0),$0032(a6)
loc_00099A:
		cmpi.b  #$02,$0010(a0)
		bne.s   loc_0009BC
		cmpi.b  #$01,$0012(a0)
		bne.s   loc_0009BC
		subq.b  #$01,$0032(a0)
		bne.s   loc_0009BC
		bclr.b  #$00,$0030(a0)
		move.b  #$00,$0001(a0)
loc_0009BC:
		rts
loc_0009BE:
		moveq.l #$00,d0
		move.w  ($FE04).w,d0
		lsl.w   #$01,d0
		addq.w  #$0004,d0
		move.b  d0,$0032(a0)
		move.b  #$06,$0012(a0)
		move.b  #$06,$0011(a0)
		move.w  #$0004,$000E(a0)
		move.b  #$00,$0010(a0)
		jmp     sub_00419A(pc)
loc_0009E8:
		bset.b  #$00,$0030(a0)
		beq.s   loc_000A06
		subq.b  #$01,$0031(a0)
		beq.s   loc_0009F8
		rts
loc_0009F8:
		bclr.b  #$00,$0030(a0)
		move.b  #$01,$0001(a0)
		rts
loc_000A06:
		move.b  #$80,$0031(a0)
		bra.w   loc_000A36
loc_000A10:
		move.w  #$01C0,$0018(a0)
		move.w  #$0100,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_03B674,$000a(a0)
		move.b  #$FF,$0033(a0)
		move.b  #$6C,$0025(a0)
loc_000A36:
		move.b  #$00,$0010(a0)
		move.w  #$0000,$000E(a0)
		jmp     (sub_00419A).l
