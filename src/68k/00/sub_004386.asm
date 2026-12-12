; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004386: 004386-004410 (confirmed: executed in the CDL runs)

sub_004386:
		move.w  #$BA80,($B156).w
		lea     ($D000).w,a0
		moveq.l #$00,d0
		move.b  (a0),d0
		beq.s   loc_0043B0
		andi.w  #$007F,d0
		asl.w   #$02,d0
		jsr     sub_004410(pc,d0.w)
		jsr     sub_0040D4(pc)
		jsr     sub_0040EC(pc)
		tst.b   (a0)
		beq.s   loc_0043B0
		jsr     sub_0041D2(pc)
loc_0043B0:
		lea     ($D040).w,a0
		moveq.l #$00,d0
		move.b  (a0),d0
		beq.s   loc_0043D4
		andi.w  #$007F,d0
		asl.w   #$02,d0
		jsr     sub_004410(pc,d0.w)
		jsr     sub_0040D4(pc)
		jsr     sub_0040EC(pc)
		tst.b   (a0)
		beq.s   loc_0043D4
		jsr     sub_00421A(pc)
loc_0043D4:
		move.w  ($B156).w,($B194).w
		lea     ($D080).w,a0
		moveq.l #$4C,d7
loc_0043E0:
		move.l  d7,-(a7)
		moveq.l #$00,d0
		move.b  (a0),d0
		beq.s   loc_004402
		andi.w  #$007F,d0
		asl.w   #$02,d0
		jsr     sub_004410(pc,d0.w)
		jsr     sub_0040D4(pc)
		jsr     sub_0040EC(pc)
		tst.b   (a0)
		beq.s   loc_004402
		jsr     sub_0041D2(pc)
loc_004402:
		lea     $0040(a0),a0
		move.l  (a7)+,d7
		dbf     d7,loc_0043E0
		bra.w   sub_00426C
