; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C2B8: 00C2B8-00C328 (confirmed: executed in the CDL runs)

sub_00C2B8:
		lea     ($A000).w,a1
		move.w  (a0)+,d2
		add.w   d2,d2
		bcc.s   loc_00C2C6
		adda.w  #$000A,a3
loc_00C2C6:
		lsl.w   #$02,d2
		movea.w d2,a5
		moveq.l #$08,d3
		moveq.l #$00,d2
		moveq.l #$00,d4
		bsr.w   sub_00C358
		move.b  (a0)+,d5
		asl.w   #$08,d5
		move.b  (a0)+,d5
		move.w  #$0010,d6
loc_00C2DE:
		moveq.l #$08,d0
		bsr.w   sub_00C3BA
		cmpi.w  #$00FC,d1
		bcc.s   loc_00C31A
		add.w   d1,d1
		move.b  $00(a1,d1.w),d0
		ext.w   d0
		bsr.w   sub_00C3CE
		move.b  $01(a1,d1.w),d1
loc_00C2FA:
		move.w  d1,d0
		andi.w  #$000F,d1
		andi.w  #$00F0,d0
		lsr.w   #$04,d0
loc_00C306:
		lsl.l   #$04,d4
		or.b    d1,d4
		subq.w  #$0001,d3
		bne.s   loc_00C314
		jmp     (a3)
loc_00C310:
		moveq.l #$00,d4
		moveq.l #$08,d3
loc_00C314:
		dbf     d0,loc_00C306
		bra.s   loc_00C2DE
loc_00C31A:
		moveq.l #$06,d0
		bsr.w   sub_00C3CE
		moveq.l #$07,d0
		bsr.w   sub_00C3CA
		bra.s   loc_00C2FA
