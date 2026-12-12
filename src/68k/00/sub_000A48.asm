; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000A48: 000A48-000A90 (traced: reached by the static sweep)

sub_000A48:
		btst.b  #$06,($B601).w
		bne.s   loc_000A52
		rts
loc_000A52:
		bset.b  #$00,$0036(a0)
		beq.s   loc_000A88
		lea     (Palette_000C2C).l,a6
		btst.b  #$00,$0035(a0)
		beq.s   loc_000A6E
		lea     (Palette_000C3A).l,a6
loc_000A6E:
		bsr.w   sub_0047B0
		subq.b  #$01,$0035(a0)
		beq.s   loc_000A7A
		rts
loc_000A7A:
		bclr.b  #$06,($B601).w
		bclr.b  #$00,$0036(a0)
		rts
loc_000A88:
		move.b  #$18,$0035(a0)
		rts
