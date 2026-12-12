; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00820A: 00820A-008410 (confirmed: executed in the CDL runs)

sub_00820A:
		subq.b  #$01,$0030(a0)
		cmpi.b  #$0C,$0030(a0)
		bcs.s   loc_008218
		rts
loc_008218:
		bsr.w   sub_00419A
		tst.b   $0030(a0)
		beq.s   loc_008224
		rts
loc_008224:
		move.b  #$00,$002B(a0)
		move.b  $0024(a0),d1
		sub.b   d1,$0025(a0)
		bcs.s   sub_00823C
		move.b  #$01,$0001(a0)
		rts
sub_00823C:
		move.l  #Anim_03FC8C,$000a(a0)
loc_008244:
		move.w  #$00A8,d7
		jsr     (sub_004AF2).l
		move.b  #$13,$0000(a0)
		move.b  #$20,$0030(a0)
		move.b  #$00,$0001(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$00,$0028(a0)
		move.l  #$FFFB0000,$001C(a0)
		move.l  #$FFFE8000,$0020(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$00,$0002(a0)
		move.b  #$01,$002E(a0)
		move.l  #$00000000,$0006(a0)
		jsr     (sub_004CBA).l
		move.b  #$13,$0000(a6)
		move.b  #$20,$0030(a6)
		move.b  #$00,$0001(a6)
		move.w  $000E(a0),$000E(a6)
		move.b  #$00,$0010(a6)
		move.l  #$FFFD0000,$001C(a6)
		move.l  #$FFFF0000,$0020(a6)
		move.w  #$0000,$000E(a6)
		move.w  $0014(a0),d1
		addi.w  #$FFF0,d1
		move.w  d1,$0014(a6)
		move.w  $0018(a0),d1
		addi.w  #$FFF4,d1
		move.w  d1,$0018(a6)
		move.l  $000A(a0),$000A(a6)
		move.b  #$00,$0002(a6)
		move.b  #$01,$002E(a6)
		jsr     (sub_004CBA).l
		move.b  #$13,$0000(a6)
		move.b  #$20,$0030(a6)
		move.b  #$00,$0001(a6)
		move.w  $000E(a0),$000E(a6)
		move.b  #$00,$0010(a6)
		move.l  #$FFFB0000,$001C(a6)
		move.l  #$00018000,$0020(a6)
		move.w  #$0000,$000E(a6)
		move.w  $0014(a0),d1
		addi.w  #$FFD8,d1
		move.w  d1,$0014(a6)
		move.w  $0018(a0),d1
		addi.w  #$000C,d1
		move.w  d1,$0018(a6)
		move.l  $000A(a0),$000A(a6)
		move.b  #$00,$0002(a6)
		move.b  #$01,$002E(a6)
		jsr     (sub_004CBA).l
		move.b  #$13,$0000(a6)
		move.b  #$20,$0030(a6)
		move.b  #$00,$0001(a6)
		move.w  $000E(a0),$000E(a6)
		move.b  #$00,$0010(a6)
		move.l  #$FFFD0000,$001C(a6)
		move.l  #$00010000,$0020(a6)
		move.w  #$0000,$000E(a6)
		move.w  $0014(a0),d1
		addi.w  #$FFF0,d1
		move.w  d1,$0014(a6)
		move.w  $0018(a0),d1
		addi.w  #$000C,d1
		move.w  d1,$0018(a6)
		move.l  $000A(a0),$000A(a6)
		move.b  #$00,$0002(a6)
		move.b  #$01,$002E(a6)
		addi.w  #$FFD8,$0014(a0)
		addi.w  #$FFF4,$0018(a0)
		rts
loc_0083D6:
		tst.b   $0028(a0)
		beq.w   loc_0064B6
		move.l  #Anim_03FC8C,d1
		move.b  #$00,d2
		move.b  #$04,d3
		bsr.w   sub_00627A
		move.b  #$01,$0001(a0)
		move.b  #$00,$002B(a0)
		move.b  #$02,$0011(a0)
		move.b  #$02,$0012(a0)
		move.b  #$00,$002E(a0)
		rts
