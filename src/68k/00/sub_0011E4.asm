; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0011E4: 0011E4-001248 (traced: reached by the static sweep)

sub_0011E4:
		bset.b  #$00,$0030(a0)
		beq.s   loc_001232
		bsr.w   sub_00117A
		tst.b   $0032(a0)
		beq.s   loc_001212
		cmpi.b  #$01,$0012(a0)
		bne.s   loc_00120E
		move.b  #$0A,$0012(a0)
		subq.b  #$01,$0032(a0)
		move.b  $0032(a0),$0010(a0)
loc_00120E:
		bsr.w   sub_00419A
loc_001212:
		cmpi.w  #$01B0,$0018(a0)
		bcs.s   loc_00121C
		rts
loc_00121C:
		move.w  #$01B0,$0018(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$00,$0001(a0)
		rts
loc_001232:
		move.l  #$FFFF0000,$0020(a0)
		move.b  #$03,$0012(a0)
		move.b  #$03,$0011(a0)
		rts
