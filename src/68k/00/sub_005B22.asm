; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005B22: 005B22-005C22 (confirmed: executed in the CDL runs)

sub_005B22:
		move.w  #$0002,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_005B34:
		cmpi.b  #$06,$0001(a0)
		beq.w   loc_005BB0
loc_005B3E:
		move.b  #$00,d5
		move.b  #$08,$0001(a0)
		bra.s   loc_005B54
loc_005B4A:
		move.b  #$01,d5
		move.b  #$05,$0001(a0)
loc_005B54:
		move.l  #$FFFF0000,d2
		move.w  #$0018,d3
		tst.b   d1
		beq.s   loc_005B6C
		move.l  #$00010000,d2
		move.w  #$0014,d3
loc_005B6C:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.l  #$FFFC0000,$001C(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bsr.w   sub_00419A
		move.b  #$10,$0036(a0)
		tst.b   d5
		beq.s   loc_005BA6
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
loc_005BA6:
		moveq.l #$a7,d7
		jsr     (sub_004AF2).l
		rts
loc_005BB0:
		bset.b  #$01,$0002(a0)
		bset.b  #$07,$0003(a1)
		move.l  a1,$0030(a0)
		move.b  #$09,$0001(a0)
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		moveq.l #$BD,d7
		jsr     (sub_004AF2).l
		rts
loc_005BE0:
		move.w  #$FFF2,$002C(a0)
		move.l  #Anim_0401D8,d1
		move.b  #$01,d2
		move.b  #$04,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$06,$0011(a0)
		move.b  #$06,$0012(a0)
		move.b  #$01,$0001(a0)
		move.b  $002B(a0),$0035(a0)
		move.b  #$08,$0037(a0)
		move.b  #$20,$0038(a0)
		rts
