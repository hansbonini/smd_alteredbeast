; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001BE6: 001BE6-002020 (traced: reached by the static sweep)

sub_001BE6:
		bset.b  #$07,$0002(a0)
		beq.w   loc_00209A
		cmpi.b  #$06,$0001(a0)
		beq.w   loc_001C5E
		cmpi.b  #$05,$0001(a0)
		beq.w   loc_001C84
		bsr.w   sub_000696
		cmpi.b  #$01,d0
		beq.w   loc_001C84
		cmpi.b  #$03,d0
		beq.w   loc_001C68
		cmpi.b  #$02,d0
		bne.s   loc_001C24
		bset.b  #$03,$003A(a0)
loc_001C24:
		jsr     sub_002152(pc)
		jsr     sub_002020(pc)
		tst.b   $0001(a0)
		beq.w   loc_001CF8
		cmpi.b  #$01,$0001(a0)
		beq.w   loc_001FA6
		cmpi.b  #$02,$0001(a0)
		beq.w   loc_001F06
		cmpi.b  #$03,$0001(a0)
		beq.w   loc_001E38
		cmpi.b  #$04,$0001(a0)
		beq.w   loc_001D4C
		rts
loc_001C5E:
		subq.b  #$01,$003E(a0)
		beq.s   loc_001C66
		rts
loc_001C66:
		rts
loc_001C68:
		move.w  #$0000,($B614).w
		move.b  #$06,$0001(a0)
		move.b  #$18,$003E(a0)
		move.w  #$0010,d1
		moveq.l #$00,d2
		bra.w   loc_0060DC
loc_001C84:
		bset.b  #$00,$003A(a0)
		bne.s   loc_001CD4
		move.b  #$06,$003B(a0)
		move.b  #$05,$0001(a0)
		bclr.b  #$01,$003A(a0)
		move.w  #$0004,d0
		move.l  #$FFF80000,d1
		move.w  $0018(a1),d7
		cmp.w   $0018(a0),d7
		bcc.s   loc_001CC2
		bset.b  #$01,$003A(a0)
		move.w  #$0000,d0
		move.l  #$00080000,d1
loc_001CC2:
		move.l  d1,$0020(a0)
		move.w  d0,$000E(a0)
		move.b  #$00,$0010(a0)
		bsr.w   sub_00419A
loc_001CD4:
		subq.b  #$01,$003B(a0)
		beq.s   loc_001CDC
		rts
loc_001CDC:
		move.l  #$00000000,$0020(a0)
		andi.b  #$FC,$003A(a0)
		andi.b  #$59,$0030(a0)
		move.b  #$00,$0001(a0)
		rts
loc_001CF8:
		bset.b  #$02,$0030(a0)
		bne.s   loc_001D38
		andi.b  #$5F,$0030(a0)
		btst.b  #$02,$000F(a0)
		beq.s   loc_001D16
		move.w  #$0004,$000E(a0)
		bra.s   loc_001D1C
loc_001D16:
		move.w  #$0000,$000E(a0)
loc_001D1C:
		move.b  #$00,$0010(a0)
		moveq.l #$00,d0
		move.w  ($FE04).w,d0
		lsl.w   #$03,d0
		move.w  #$0020,d1
		sub.w   d0,d1
		move.b  d1,$0033(a0)
		jmp     sub_00419A(pc)
loc_001D38:
		subq.b  #$01,$0033(a0)
		bne.s   loc_001D4A
		bclr.b  #$01,$0030(a0)
		bclr.b  #$02,$0030(a0)
loc_001D4A:
		rts
loc_001D4C:
		bset.b  #$02,$0030(a0)
		bne.s   loc_001DAC
		bset.b  #$07,$0030(a0)
		btst.b  #$04,$003A(a0)
		beq.s   loc_001D76
		move.w  #$0014,$0034(a0)
		move.w  #$0000,$000E(a0)
		bset.b  #$03,$0002(a0)
		bra.s   loc_001D88
loc_001D76:
		move.w  #$0010,$0034(a0)
		move.w  #$0004,$000E(a0)
		bclr.b  #$03,$0002(a0)
loc_001D88:
		move.b  #$18,$0031(a0)
		move.b  #$00,$0010(a0)
		btst.l  #$00,d0
		bne.s   loc_001DA2
		bset.b  #$05,$0030(a0)
		bra.s   loc_001DA8
loc_001DA2:
		bclr.b  #$05,$0030(a0)
loc_001DA8:
		jmp     sub_00419A(pc)
loc_001DAC:
		btst.b  #$07,$0030(a0)
		beq.s   loc_001E0A
		addq.b  #$01,$0036(a0)
		cmpi.b  #$0A,$0036(a0)
		bne.s   loc_001E36
		bchg.b  #$02,$000F(a0)
		move.b  #$00,$0036(a0)
		addq.b  #$01,$0037(a0)
		cmpi.b  #$02,$0037(a0)
		bne.s   loc_001E00
		move.b  #$00,$0037(a0)
		bclr.b  #$07,$0030(a0)
		move.w  $0034(a0),d1
		move.w  #$0014,d0
		cmpi.w  #$0010,d1
		beq.s   loc_001DF6
		move.w  #$0010,d0
loc_001DF6:
		move.w  d0,$000E(a0)
		move.b  #$00,$0010(a0)
loc_001E00:
		move.b  #$01,$0038(a0)
		jmp     sub_00419A(pc)
loc_001E0A:
		tst.b   $0038(a0)
		beq.s   loc_001E1E
		subq.b  #$01,$0038(a0)
		jsr     sub_004CBA(pc)
		move.b  #$2B,$0000(a6)
loc_001E1E:
		subq.b  #$01,$0031(a0)
		bne.s   loc_001E36
		bclr.b  #$02,$0030(a0)
		move.b  #$03,$0001(a0)
		bset.b  #$04,$0030(a0)
loc_001E36:
		rts
loc_001E38:
		bset.b  #$02,$0030(a0)
		bne.s   loc_001EB4
		btst.b  #$04,$0030(a0)
		beq.s   loc_001E62
		move.l  #$FFFB0000,$0020(a0)
		btst.b  #$04,$003A(a0)
		bne.s   loc_001E80
		move.l  #$00050000,$0020(a0)
		bra.s   loc_001E70
loc_001E62:
		btst.l  #$07,d0
		beq.s   loc_001E78
		move.l  #$00038000,$0020(a0)
loc_001E70:
		move.w  #$0004,$000E(a0)
		bra.s   loc_001E86
loc_001E78:
		move.l  #$FFFC8000,$0020(a0)
loc_001E80:
		move.w  #$0000,$000E(a0)
loc_001E86:
		move.b  #$00,$0010(a0)
		bclr.b  #$04,$0030(a0)
		bne.s   loc_001EA8
		btst.l  #$00,d0
		bne.s   loc_001EA2
		bset.b  #$05,$0030(a0)
		bra.s   loc_001EA8
loc_001EA2:
		bclr.b  #$05,$0030(a0)
loc_001EA8:
		move.b  #$08,$0012(a0)
		move.b  #$08,$0011(a0)
loc_001EB4:
		jsr     sub_002128(pc)
		jsr     sub_00419A(pc)
		movea.w #$D000,a1
		btst.b  #$05,$0030(a0)
		beq.s   loc_001ECC
		movea.w #$D040,a1
loc_001ECC:
		move.w  $0018(a0),d0
		sub.w   $0018(a1),d0
		btst.l  #$07,d0
		beq.w   loc_001EDE
		neg.w   d0
loc_001EDE:
		subi.w  #$0040,d0
		bcc.s   loc_001F04
		move.b  #$00,$0010(a0)
		move.l  #$00000000,$0020(a0)
		andi.b  #$F9,$0030(a0)
		bclr.b  #$04,$003A(a0)
		move.b  #$02,$0001(a0)
loc_001F04:
		rts
loc_001F06:
		bset.b  #$02,$0030(a0)
		bne.s   loc_001F46
		btst.l  #$07,d0
		beq.s   loc_001F22
		move.w  #$001C,$000E(a0)
		bset.b  #$03,$0030(a0)
		bra.s   loc_001F2E
loc_001F22:
		move.w  #$0018,$000E(a0)
		bclr.b  #$03,$0030(a0)
loc_001F2E:
		move.b  #$00,$0010(a0)
		move.b  #$0C,$0012(a0)
		move.b  #$0C,$0011(a0)
		bset.b  #$01,$0002(a0)
loc_001F46:
		movem.l d0,-(a7)
		btst.b  #$01,($B104).w
		bne.s   loc_001F62
		btst.b  #$01,($D003).w
		bne.s   loc_001F62
		lea     ($D000).w,a3
		bsr.w   sub_0023B2
loc_001F62:
		btst.b  #$02,($B104).w
		bne.s   loc_001F7A
		btst.b  #$01,($D043).w
		bne.s   loc_001F7A
		lea     ($D040).w,a3
		bsr.w   sub_0023B2
loc_001F7A:
		movem.l (a7)+,d0
		jsr     sub_00419A(pc)
		cmpi.b  #$01,$0012(a0)
		beq.s   loc_001F8C
		rts
loc_001F8C:
		bclr.b  #$01,$0002(a0)
		bclr.b  #$02,$0030(a0)
		move.b  #$00,$0001(a0)
		bset.b  #$06,$0030(a0)
		rts
loc_001FA6:
		bset.b  #$02,$0030(a0)
		bne.s   loc_001FE6
		btst.l  #$07,d0
		beq.s   loc_001FC2
		move.w  #$000C,$000E(a0)
		bset.b  #$03,$0030(a0)
		bra.s   loc_001FCE
loc_001FC2:
		move.w  #$0008,$000E(a0)
		bclr.b  #$03,$0030(a0)
loc_001FCE:
		move.b  #$08,$0012(a0)
		move.b  #$08,$0011(a0)
		move.b  #$02,$0032(a0)
		bset.b  #$01,$0002(a0)
loc_001FE6:
		jsr     sub_00419A(pc)
		cmpi.b  #$01,$0010(a0)
		bne.s   loc_00201E
		cmpi.b  #$01,$0012(a0)
		bne.s   loc_00201E
		subq.b  #$01,$0032(a0)
		bne.s   loc_00201E
		bclr.b  #$01,$0002(a0)
		bclr.b  #$02,$0030(a0)
		move.b  #$00,$0010(a0)
		move.b  #$00,$0001(a0)
		bset.b  #$06,$0030(a0)
loc_00201E:
		rts
