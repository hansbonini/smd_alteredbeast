; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008D16: 008D16-008D84 (confirmed: executed in the CDL runs)

sub_008D16:
		subq.b  #$01,($B60A).w
		beq.s   loc_008D1E
		rts
loc_008D1E:
		move.b  #$02,($B60A).w
		addq.b  #$01,($B60B).w
		addq.b  #$01,($B60D).w
		lea     (PaletteFade_8EA2).l,a1
		move.b  -$0002(a1),d1
		cmp.b   ($B60B).w,d1
		bne.s   loc_008D42
		move.b  #$00,($B60B).w
loc_008D42:
		moveq.l #$00,d0
		move.b  ($B60B).w,d0
		lsl.w   #$02,d0
		adda.l  d0,a1
		movea.l (a1),a6
		bsr.w   sub_0047B6
		lea     (PaletteFade_8F06).l,a1
		move.b  -$0002(a1),d1
		cmp.b   ($B60D).w,d1
		bne.s   loc_008D68
		move.b  #$00,($B60D).w
loc_008D68:
		moveq.l #$00,d0
		move.b  ($B60D).w,d0
		lsl.w   #$02,d0
		adda.l  d0,a1
		movea.l (a1),a6
		bsr.w   sub_0047B6
		clr.w   ($B080).w
		bset.b  #$00,($B14A).w
		rts
