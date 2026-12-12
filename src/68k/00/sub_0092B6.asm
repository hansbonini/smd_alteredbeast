; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0092B6: 0092B6-009318 (confirmed: executed in the CDL runs)

sub_0092B6:
		btst.b  #$05,($B605).w
		bne.s   loc_0092D6
		lea     (Palette_009D5A).l,a6
		btst.b  #$00,($B611).w
		bne.s   loc_0092D2
		lea     (Palette_009D68).l,a6
loc_0092D2:
		bsr.w   sub_0047B0
loc_0092D6:
		subq.b  #$01,($B611).w
		beq.s   loc_0092DE
		rts
loc_0092DE:
		move.b  #$04,($B611).w
		lea     (PaletteFade_9CE0).l,a1
		moveq.l #$00,d0
		move.b  ($B610).w,d0
		lsl.w   #$02,d0
		adda.l  d0,a1
		movea.l (a1),a6
		bsr.w   sub_0047B0
		addq.b  #$01,($B610).w
		cmpi.b  #$08,($B610).w
		bne.s   loc_009316
		bset.b  #$05,($B605).w
		subq.b  #$01,($B610).w
		move.b  #$FF,($B611).w
loc_009316:
		rts
