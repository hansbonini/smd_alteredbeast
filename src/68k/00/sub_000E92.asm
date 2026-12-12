; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000E92: 000E92-001026 (traced: reached by the static sweep)

sub_000E92:
		bset.b  #$07,$0002(a0)
		beq.w   loc_000F7A
		tst.b   ($E380).w
		beq.w   sub_004120
		cmpi.b  #$02,$0001(a0)
		beq.w   loc_000F68
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_000F04
		subq.b  #$01,$0038(a0)
		bne.s   loc_000EDA
		move.b  #$10,$0038(a0)
		jsr     sub_00224C(pc)
		cmpi.b  #$02,d0
		beq.w   loc_000F42
		cmpi.b  #$03,d0
		beq.s   loc_000F26
		tst.b   d5
		bne.w   loc_000F26
loc_000EDA:
		jsr     sub_00419A(pc)
		move.b  $0010(a0),d0
		bne.s   loc_000EF6
		move.l  #$00000000,$0020(a0)
		move.l  #$00000000,$001C(a0)
		rts
loc_000EF6:
		move.l  $002E(a0),$001C(a0)
		move.l  $0032(a0),$0020(a0)
		rts
loc_000F04:
		lea     (Palette_0010C6).l,a6
		btst.b  #$00,$0036(a0)
		bne.s   loc_000F18
		lea     (Palette_0010D0).l,a6
loc_000F18:
		jsr     sub_0047B0(pc)
		subq.b  #$01,$0036(a0)
		beq.w   loc_00100A
		rts
loc_000F26:
		move.b  #$02,$0001(a0)
		move.b  #$08,$0012(a0)
		move.b  #$08,$0011(a0)
		move.w  #$0004,$000E(a0)
		jmp     sub_00419A(pc)
loc_000F42:
		move.l  #$00000000,$0020(a0)
		move.l  #$00000000,$001C(a0)
		move.b  #$01,$0001(a0)
		move.b  #$0C,$0036(a0)
		move.b  #$00,$0010(a0)
		jmp     sub_00419A(pc)
loc_000F68:
		jsr     sub_00419A(pc)
		cmpi.b  #$02,$0010(a0)
		beq.s   loc_000F76
		rts
loc_000F76:
		jmp     sub_004120(pc)
loc_000F7A:
		move.b  #$01,$0038(a0)
		moveq.l #$B4,d7
		bsr.w   sub_004AF2
		bset.b  #$01,$0002(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_03561C,$000a(a0)
		movea.l #data_001026,a1
		moveq.l #$00,d0
		move.b  $0037(a0),d0
		lsl.w   #$02,d0
		adda.l  d0,a1
		move.w  ($E358).w,d1
		move.w  ($E354).w,d2
		moveq.l #$00,d0
		move.b  (a1)+,d0
		add.w   d0,d1
		move.w  d1,$0018(a0)
		move.b  (a1)+,d0
		sub.w   d0,d2
		move.w  d2,$0014(a0)
		move.b  (a1)+,d0
		swap    d0
		lsr.l   #$04,d0
		btst.l  #$13,d0
		beq.s   loc_000FD6
		ori.l   #$FFF00000,d0
loc_000FD6:
		move.l  d0,$0020(a0)
		moveq.l #$00,d0
		move.b  (a1),d0
		swap    d0
		lsr.l   #$04,d0
		btst.l  #$13,d0
		beq.s   loc_000FEE
		ori.l   #$FFF00000,d0
loc_000FEE:
		move.l  d0,$001C(a0)
		move.l  $001C(a0),$002E(a0)
		move.l  $0020(a0),$0032(a0)
		move.b  #$30,$0025(a0)
		move.b  #$02,$0024(a0)
loc_00100A:
		move.b  #$10,$0012(a0)
		move.b  #$10,$0011(a0)
		move.b  #$00,$0001(a0)
		move.w  #$0000,$000E(a0)
		jmp     sub_00419A(pc)
