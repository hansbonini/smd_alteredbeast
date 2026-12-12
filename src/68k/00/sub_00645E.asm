; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00645E: 00645E-00670C (confirmed: executed in the CDL runs)

sub_00645E:
		move.b  #$00,d6
		bsr.w   sub_0025E0
		beq.w   loc_0064AC
		move.b  #$01,d6
		move.b  #$00,d5
		move.l  $0018(a0),d0
		cmp.l   $0018(a1),d0
		bcc.s   loc_006480
		move.b  #$01,d5
loc_006480:
		move.w  #$0001,d0
		move.w  $002C(a0),d1
		bsr.w   sub_002638
		bne.s   loc_0064B0
		move.w  #$0001,d0
		move.w  #$0000,d1
		bsr.w   sub_002638
		bne.s   loc_0064B0
		move.w  #$0001,d0
		move.w  $002C(a0),d1
		neg.w   d1
		bsr.w   sub_002638
		bne.s   loc_0064B0
loc_0064AC:
		move.b  d6,d0
		rts
loc_0064B0:
		move.b  #$02,d0
		rts
loc_0064B6:
		movea.l a0,a1
		movea.w #$D100,a6
		moveq.l #$09,d7
loc_0064BE:
		tst.b   $0000(a6)
		beq.s   loc_0064CC
		lea     $0040(a6),a6
		dbf     d7,loc_0064BE
loc_0064CC:
		bclr.b  #$07,$0002(a0)
		move.b  #$01,$0028(a0)
		moveq.l #$0F,d7
loc_0064DA:
		move.l  (a1)+,(a6)+
		dbf     d7,loc_0064DA
		bra.w   sub_004120
loc_0064E4:
		movea.w #$D100,a1
		moveq.l #$09,d7
loc_0064EA:
		tst.b   $0000(a1)
		beq.s   loc_0064F8
		lea     $0040(a1),a1
		dbf     d7,loc_0064EA
loc_0064F8:
		move.b  #$1D,$0000(a1)
		move.l  $0018(a0),$0018(a1)
		move.l  $0014(a0),$0014(a1)
		andi.l  #$FFF00000,$0014(a1)
		move.w  #$0000,d1
		cmpi.b  #$0D,$0000(a0)
		beq.s   loc_006540
		move.w  #$0004,d1
		cmpi.b  #$16,$0000(a0)
		beq.s   loc_006540
		move.w  #$0008,d1
		cmpi.b  #$15,$0000(a0)
		beq.s   loc_006540
		move.w  #$000C,d1
		cmpi.b  #$17,$0000(a0)
loc_006540:
		move.w  d1,$000E(a1)
		move.b  #$20,$0034(a1)
		move.b  #$00,$002B(a1)
		bra.w   sub_004120
loc_006554:
		moveq.l #$A8,d7
		jsr     (sub_004AF2).l
		addi.w  #$FFF4,d2
		add.w   d2,$0014(a0)
		move.w  d0,$000E(a0)
		bsr.w   sub_004CBA
		move.b  #$09,$0000(a6)
		move.w  $000E(a0),$000E(a6)
		move.b  #$00,$0010(a6)
		move.b  #$00,$0002(a6)
		move.l  #$FFFE0000,$001C(a6)
		move.l  #$00020000,$0020(a6)
		move.w  $0014(a0),d1
		addq.w  #$0006,d1
		move.w  d1,$0014(a6)
		move.w  $0018(a0),d1
		addi.w  #$0000,d1
		move.w  d1,$0018(a6)
		move.b  #$24,$0030(a6)
		tst.b   $002A(a0)
		bne.s   loc_0065BA
		neg.l   $0020(a6)
loc_0065BA:
		bsr.w   sub_004CBA
		move.b  #$09,$0000(a6)
		move.w  $000E(a0),$000E(a6)
		move.b  #$00,$0010(a6)
		move.b  #$00,$0002(a6)
		move.l  #$FFFE0000,$001C(a6)
		move.w  $0014(a0),d1
		addq.w  #$0006,d1
		move.w  d1,$0014(a6)
		move.w  $0018(a0),d1
		addi.w  #$0000,d1
		move.w  d1,$0018(a6)
		move.b  #$2C,$0030(a6)
		move.l  #$00010000,$0020(a6)
		tst.b   $002A(a0)
		bne.s   loc_00660C
		neg.l   $0020(a6)
loc_00660C:
		bsr.w   sub_004CBA
		move.b  #$09,$0000(a6)
		move.w  $000E(a0),$000E(a6)
		move.b  #$01,$0010(a6)
		move.b  #$00,$0002(a6)
		move.l  #$FFFE0000,$001C(a6)
		move.w  $0014(a0),d1
		addi.w  #$000A,d1
		move.w  d1,$0014(a6)
		move.w  $0018(a0),d1
		addi.w  #$0000,d1
		move.w  d1,$0018(a6)
		move.b  #$14,$0030(a6)
		move.l  #$00040000,$0020(a6)
		tst.b   $002A(a0)
		bne.s   loc_006660
		neg.l   $0020(a6)
loc_006660:
		bsr.w   sub_004CBA
		move.b  #$09,$0000(a6)
		move.w  $000E(a0),$000E(a6)
		move.b  #$01,$0010(a6)
		move.b  #$00,$0002(a6)
		move.l  #$FFFE0000,$001C(a6)
		move.w  $0014(a0),d1
		addi.w  #$0010,d1
		move.w  d1,$0014(a6)
		move.w  $0018(a0),d1
		addi.w  #$0000,d1
		move.w  d1,$0018(a6)
		move.b  #$1C,$0030(a6)
		move.l  #$00030000,$0020(a6)
		tst.b   $002A(a0)
		bne.s   loc_0066B4
		neg.l   $0020(a6)
loc_0066B4:
		bsr.w   sub_004CBA
		move.b  #$09,$0000(a6)
		move.w  $000E(a0),$000E(a6)
		move.b  #$01,$0010(a6)
		move.b  #$00,$0002(a6)
		move.l  #$FFFE0000,$001C(a6)
		move.w  $0014(a0),d1
		addi.w  #$0010,d1
		move.w  d1,$0014(a6)
		move.w  $0018(a0),d1
		addi.w  #$0000,d1
		move.w  d1,$0018(a6)
		move.b  #$34,$0030(a6)
		move.l  #$00018000,$0020(a6)
		tst.b   $002A(a0)
		bne.s   loc_006708
		neg.l   $0020(a6)
loc_006708:
		bra.w   sub_004120
