; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000D86: 000D86-000E92 (traced: reached by the static sweep)

sub_000D86:
		bset.b  #$07,$0002(a0)
		beq.w   loc_000E50
		move.w  ($E398).w,$0018(a0)
		move.w  ($E394).w,$0014(a0)
		jsr     sub_00224C(pc)
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_000DCA
		bset.b  #$00,$0030(a0)
		beq.w   loc_000DC6
		subq.b  #$01,$0031(a0)
		bne.s   loc_000DC4
		bclr.b  #$00,$0030(a0)
		move.b  #$01,$0001(a0)
loc_000DC4:
		rts
loc_000DC6:
		jmp     loc_000E82(pc)
loc_000DCA:
		bset.b  #$00,$0030(a0)
		beq.w   loc_000E34
		btst.b  #$01,($B104).w
		beq.s   loc_000DE4
		btst.b  #$02,($B104).w
		bne.s   loc_000E22
loc_000DE4:
		subq.b  #$01,$0031(a0)
		beq.s   loc_000E24
		tst.b   $0032(a0)
		beq.s   loc_000E22
		subq.b  #$01,$0033(a0)
		bne.s   loc_000E22
		move.b  #$0B,$0033(a0)
		subq.b  #$01,$0032(a0)
		jsr     sub_004CBA(pc)
		move.b  #$27,$0000(a6)
		move.b  $0034(a0),$0037(a6)
		addq.b  #$01,$0034(a0)
		cmpi.b  #$28,$0034(a0)
		bne.s   loc_000E22
		move.b  #$00,$0034(a0)
loc_000E22:
		rts
loc_000E24:
		bclr.b  #$00,$0030(a0)
		move.b  #$00,$0001(a0)
		jmp     sub_00419A(pc)
loc_000E34:
		move.b  #$E0,$0031(a0)
		move.b  #$03,$0033(a0)
		move.b  #$0A,$0032(a0)
		move.b  #$01,$0010(a0)
		jmp     sub_00419A(pc)
loc_000E50:
		move.b  #$00,($B601).w
		move.b  #$00,($B602).w
		move.b  #$00,($B600).w
		move.w  #$0170,$0018(a0)
		move.w  #$0120,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_035504,$000a(a0)
		move.b  #$00,$0001(a0)
loc_000E82:
		move.b  #$C0,$0031(a0)
		move.b  #$00,$0010(a0)
		jmp     sub_00419A(pc)
