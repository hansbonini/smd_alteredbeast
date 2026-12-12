; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001386: 001386-001560 (traced: reached by the static sweep)

sub_001386:
		bset.b  #$07,$0002(a0)
		beq.w   loc_0014A6
		tst.b   ($E340).w
		beq.w   sub_004120
		cmpi.b  #$04,$0001(a0)
		beq.w   loc_001476
		jsr     sub_00224C(pc)
		cmpi.b  #$02,d0
		beq.w   loc_001484
		tst.b   d5
		bne.w   loc_001484
		cmpi.b  #$03,$0001(a0)
		beq.w   loc_001466
		cmpi.w  #$0140,$0014(a0)
		bcc.w   sub_004120
		move.w  $0038(a0),d5
		moveq.l #$40,d2
		bsr.w   sub_001560
		tst.b   $0001(a0)
		beq.s   loc_001436
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_00144E
		addq.b  #$01,$003A(a0)
		cmpi.b  #$02,$003A(a0)
		bne.s   loc_001434
		move.b  #$00,$003A(a0)
		addq.w  #$0001,$0036(a0)
		lea     ($D000).w,a1
		lea     ($D040).w,a2
		lea     ($E379).w,a3
		cmpi.b  #$01,(a3)
		beq.s   loc_001410
		lea     ($D040).w,a1
		lea     ($D000).w,a2
loc_001410:
		tst.b   $0000(a1)
		bne.s   loc_00141E
		tst.b   $0000(a2)
		beq.s   loc_001434
		movea.l a2,a1
loc_00141E:
		move.w  #$0001,d1
		move.w  $0018(a1),d2
		cmp.w   $0018(a0),d2
		bcc.s   loc_001430
		move.w  #$FFFF,d1
loc_001430:
		add.w   d1,$0034(a0)
loc_001434:
		rts
loc_001436:
		subq.w  #$0001,$0034(a0)
		subq.w  #$0001,$0032(a0)
		cmpi.w  #$0010,$0032(a0)
		bcc.s   loc_00144C
		move.b  #$01,$0001(a0)
loc_00144C:
		rts
loc_00144E:
		subq.w  #$0001,$0034(a0)
		addq.w  #$0001,$0032(a0)
		cmpi.w  #$0070,$0032(a0)
		bcs.s   loc_001464
		move.b  #$02,$0001(a0)
loc_001464:
		rts
loc_001466:
		bsr.w   sub_00419A
		addi.l  #$FFFFE000,$0020(a0)
		bra.w   sub_00623A
loc_001476:
		cmpi.b  #$01,$0010(a0)
		beq.w   sub_00419A
		jmp     sub_004120(pc)
loc_001484:
		move.b  #$04,$0001(a0)
		move.w  #$0004,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$0C,$0012(a0)
		move.b  #$0C,$0011(a0)
		jmp     sub_00419A(pc)
loc_0014A6:
		cmpi.b  #$05,($E341).w
		beq.s   loc_0014EA
		move.w  ($E354).w,d0
		addq.w  #$0008,d0
		move.w  d0,$0014(a0)
		move.w  ($E358).w,d0
		subi.w  #$0058,d0
		move.w  d0,$0018(a0)
		move.b  #$03,$0001(a0)
		move.l  #$00024000,$001C(a0)
		move.w  #$2020,$0034(a0)
		move.l  #$FFFFD000,$0030(a0)
		move.l  #$FFFD8000,$0020(a0)
		bra.s   loc_001520
loc_0014EA:
		move.w  #$0050,$0032(a0)
		move.w  ($E358).w,d0
		subi.w  #$0070,d0
		move.w  d0,$0034(a0)
		move.w  #$00C8,$0036(a0)
		move.w  #$01C0,$0018(a0)
		move.w  #$00F0,$0014(a0)
		move.w  #$0020,$0030(a0)
		move.w  #$0008,$0038(a0)
		move.b  #$00,$0001(a0)
loc_001520:
		move.b  #$04,$0024(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$04,$0012(a0)
		move.b  #$04,$0011(a0)
		bset.b  #$00,$0002(a0)
		bset.b  #$01,$0002(a0)
		move.l  #Anim_03DFAC,$000a(a0)
		btst.b  #$01,$002F(a0)
		beq.s   loc_00155C
		move.l  #Anim_03DF8A,$000a(a0)
loc_00155C:
		jmp     sub_00419A(pc)
