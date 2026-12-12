; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0016A4: 0016A4-001806 (traced: reached by the static sweep)

sub_0016A4:
		subq.b  #$01,$003F(a0)
		beq.s   loc_0016AC
		rts
loc_0016AC:
		rts
loc_0016AE:
		clr.b   ($B600).w
		clr.b   ($B605).w
		clr.w   ($B614).w
		clr.b   ($B601).w
		clr.b   ($B603).w
		clr.b   ($B604).w
		clr.b   ($B61E).w
		clr.l   $001C(a0)
		clr.l   $0020(a0)
		move.b  #$03,$0001(a0)
		move.b  #$20,$003F(a0)
		move.w  #$0020,d1
		move.w  #$FFD8,d2
		bra.w   loc_0060DC
loc_0016EA:
		subq.b  #$01,$0038(a0)
		bne.s   loc_001704
		move.b  #$01,$0001(a0)
		move.b  #$06,$003B(a0)
		move.b  #$01,$003E(a0)
		rts
loc_001704:
		subq.b  #$01,$0039(a0)
		bne.s   loc_001736
		cmpi.b  #$03,$003F(a0)
		beq.s   loc_001720
		addq.b  #$01,$003F(a0)
		jsr     sub_004CBA(pc)
		move.b  #$2A,$0000(a6)
loc_001720:
		move.b  #$02,$0001(a0)
		move.b  #$10,$003E(a0)
		move.w  #$0004,$000E(a0)
		jmp     sub_00419A(pc)
loc_001736:
		subq.b  #$01,$003A(a0)
		bne.s   loc_001746
		move.b  #$60,$003A(a0)
		neg.w   $003C(a0)
loc_001746:
		move.w  $003C(a0),d5
		jmp     loc_00077A(pc)
loc_00174E:
		subq.b  #$01,$003E(a0)
		beq.s   loc_001756
		rts
loc_001756:
		move.b  #$0B,$003E(a0)
		subq.b  #$01,$003B(a0)
		bne.s   loc_00177C
		move.b  #$00,$0001(a0)
		moveq.l #$00,d0
		move.w  ($FE04).w,d0
		lsl.w   #$06,d0
		move.w  #$0080,d1
		sub.w   d0,d1
		move.b  d1,$0038(a0)
		rts
loc_00177C:
		jsr     sub_004CBA(pc)
		move.b  #$29,$0000(a6)
		rts
loc_001788:
		subq.b  #$01,$003E(a0)
		beq.w   loc_0017F0
		rts
loc_001792:
		clr.b   ($B603).w
		clr.b   ($B604).w
		move.b  #$02,$0024(a0)
		bset.b  #$01,$0002(a0)
		move.w  #$0180,$0018(a0)
		move.w  #$00EC,$0014(a0)
		move.w  #$0150,$0034(a0)
		move.w  #$011C,$0036(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_03EF5C,$000a(a0)
		move.w  #$0058,$0032(a0)
		move.w  #$0080,$0030(a0)
		move.b  #$60,$003A(a0)
		move.w  #$0001,$003C(a0)
		move.b  #$80,$0038(a0)
		move.b  #$6C,$0025(a0)
loc_0017F0:
		move.w  #$0000,$000E(a0)
		move.b  #$a0,$0039(a0)
		move.b  #$00,$0001(a0)
		jmp     sub_00419A(pc)
