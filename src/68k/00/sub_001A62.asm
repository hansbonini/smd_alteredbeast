; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001A62: 001A62-001B36 (traced: reached by the static sweep)

sub_001A62:
		bset.b  #$01,($B601).w
		bne.s   loc_001AB0
		move.b  #$30,($B604).w
		lea     ($E365).w,a1
		cmpi.b  #$22,$0000(a0)
		bne.s   loc_001A80
		lea     ($E377).w,a1
loc_001A80:
		clr.b   ($B603).w
		cmpi.b  #$54,(a1)
		bhi.s   loc_001AB0
		move.b  #$02,($B603).w
		cmpi.b  #$30,(a1)
		bhi.s   loc_001AB0
		move.b  #$04,($B603).w
		cmpi.b  #$0C,(a1)
		bhi.s   loc_001AB0
		move.b  #$06,($B603).w
		move.b  #$01,($B61E).w
		bra.s   loc_001AF0
loc_001AB0:
		tst.b   ($B61E).w
		bne.s   loc_001AF0
		moveq.l #$00,d0
		move.b  ($B603).w,d0
		btst.b  #$00,($B604).w
		bne.s   loc_001AC6
		addq.b  #$01,d0
loc_001AC6:
		andi.w  #$0007,d0
		lsl.w   #$02,d0
		lea     (PaletteCycle_1B36).l,a1
		cmpi.b  #$22,$0000(a0)
		bne.s   loc_001AE0
		lea     (PaletteCycle_159C).l,a1
loc_001AE0:
		movea.l $00(a1,d0.w),a6
		jsr     sub_0047B0(pc)
		subq.b  #$01,($B604).w
		beq.s   loc_001B2E
		rts
loc_001AF0:
		subq.b  #$01,($B604).w
		beq.s   loc_001B28
		moveq.l #$00,d0
		move.b  ($B603).w,d0
		btst.b  #$00,($B604).w
		bne.s   loc_001B06
		addq.b  #$01,d0
loc_001B06:
		andi.w  #$0007,d0
		lsl.w   #$02,d0
		lea     (PaletteCycle_1B36).l,a1
		cmpi.b  #$22,$0000(a0)
		bne.s   loc_001B20
		lea     (PaletteCycle_159C).l,a1
loc_001B20:
		movea.l $00(a1,d0.w),a6
		bra.w   sub_0047B0
loc_001B28:
		move.b  #$00,($B61E).w
loc_001B2E:
		andi.b  #$F9,($B601).w
		rts
