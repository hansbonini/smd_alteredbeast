; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0012FA: 0012FA-001386 (traced: reached by the static sweep)

sub_0012FA:
		move.b  $0004(a0),$0036(a0)
		move.b  #$a1,$0004(a0)
		bsr.w   sub_000696
		move.b  $0036(a0),$0004(a0)
		tst.b   d0
		beq.s   loc_001330
		cmpi.b  #$01,d0
		beq.s   loc_001334
		move.b  $0033(a1),d7
		sub.b   d7,$0037(a0)
		beq.w   loc_0016AE
		bcs.w   loc_0016AE
		bset.b  #$02,($B601).w
loc_001330:
		bsr.w   sub_000696
loc_001334:
		rts
sub_001336:
		clr.b   ($B603).w
		clr.b   ($B604).w
		move.w  #$01B8,$0018(a0)
		move.w  #$010C,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.w  #$0020,$0034(a0)
		move.l  #Anim_03DAF6,$000a(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$00,$0001(a0)
		move.b  #$00,$0010(a0)
		move.b  #$6C,$0025(a0)
		move.b  #$6C,$0037(a0)
		move.b  #$01,$0039(a0)
		jmp     sub_00419A(pc)
