; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00224C: 00224C-002372 (confirmed: executed in the CDL runs)

sub_00224C:
		cmpi.b  #$08,(a0)
		beq.w   loc_002344
		moveq.l #$00,d2
		moveq.l #$00,d3
		moveq.l #$00,d4
		tst.b   ($D080).w
		beq.s   loc_00228C
		lea     ($D080).w,a3
		jsr     sub_00253A(pc)
		cmpi.b  #$03,d0
		beq.w   loc_00233A
		cmpi.b  #$02,d0
		beq.w   loc_00233A
		or.b    d5,d4
		cmpi.b  #$01,d0
		bne.s   loc_00228C
		lea     ($D000).w,a1
		tst.b   (a1)
		beq.s   loc_0022C6
		moveq.l #$01,d2
		move.b  d1,d3
loc_00228C:
		btst.b  #$01,($D003).w
		bne.s   loc_0022C6
		btst.b  #$01,($B104).w
		bne.s   loc_0022C6
		lea     ($D000).w,a3
		jsr     sub_002372(pc)
		cmpi.b  #$03,d0
		beq.w   loc_00233A
		cmpi.b  #$02,d0
		beq.w   loc_00233A
		or.b    d5,d4
		cmpi.b  #$01,d0
		bne.s   loc_0022C6
		lea     ($D000).w,a1
		move.b  #$01,d2
		move.b  d1,d3
loc_0022C6:
		tst.b   ($D0C0).w
		beq.w   loc_0022F8
		lea     ($D0C0).w,a3
		jsr     sub_00253A(pc)
		cmpi.b  #$03,d0
		beq.s   loc_002334
		cmpi.b  #$02,d0
		beq.s   loc_002334
		or.b    d5,d4
		cmpi.b  #$01,d0
		bne.s   loc_0022F8
		lea     ($D040).w,a2
		tst.b   (a2)
		beq.s   loc_00232C
		move.b  #$01,d2
		move.b  d1,d3
loc_0022F8:
		btst.b  #$01,($D043).w
		bne.s   loc_00232C
		btst.b  #$02,($B104).w
		bne.s   loc_00232C
		lea     ($D040).w,a3
		jsr     sub_002372(pc)
		cmpi.b  #$03,d0
		beq.s   loc_002334
		cmpi.b  #$02,d0
		beq.s   loc_002334
		or.b    d5,d4
		cmpi.b  #$01,d0
		bne.s   loc_00232C
		lea     ($D040).w,a1
		move.b  d0,d0
		rts
loc_00232C:
		move.b  d4,d5
		move.b  d3,d1
		move.b  d2,d0
		rts
loc_002334:
		lea     ($D040).w,a1
		bra.s   loc_00233E
loc_00233A:
		lea     ($D000).w,a1
loc_00233E:
		moveq.l #$01,d5
		move.b  d0,d0
		rts
loc_002344:
		btst.b  #$01,($B104).w
		bne.s   loc_002358
		lea     ($D000).w,a3
		jsr     sub_002372(pc)
		tst.b   d0
		bne.s   loc_00233A
loc_002358:
		btst.b  #$02,($B104).w
		bne.s   loc_00236C
		lea     ($D040).w,a3
		jsr     sub_002372(pc)
		tst.b   d0
		bne.s   loc_002334
loc_00236C:
		move.b  #$00,d0
		rts
