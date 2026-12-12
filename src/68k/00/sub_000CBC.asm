; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000CBC: 000CBC-000D86 (traced: reached by the static sweep)

sub_000CBC:
		move.b  $0025(a0),$0034(a0)
		bsr.w   sub_000696
		cmpi.b  #$03,d0
		beq.s   loc_000D24
		cmpi.b  #$02,d0
		beq.s   loc_000D08
		move.b  #$00,$0033(a0)
		cmpi.b  #$01,($E341).w
		bne.s   loc_000D06
		move.b  $0004(a0),d0
		move.b  d0,$0030(a0)
		subq.b  #$01,d0
		tst.b   ($E341).w
		beq.s   loc_000CF2
		subq.b  #$01,d0
loc_000CF2:
		move.b  d0,$0004(a0)
		bsr.w   sub_000696
		move.b  $0030(a0),$0004(a0)
		move.b  $0034(a0),$0025(a0)
loc_000D06:
		rts
loc_000D08:
		tst.b   $0033(a0)
		bne.s   loc_000D1C
		move.b  #$01,$0033(a0)
		bset.b  #$00,$0031(a0)
		rts
loc_000D1C:
		move.b  $0034(a0),$0025(a0)
		rts
loc_000D24:
		move.b  #$02,$0001(a0)
		rts
loc_000D2C:
		cmpi.b  #$01,($E341).w
		beq.s   loc_000D48
		bclr.b  #$00,($FFFFE370).l
		move.b  #$01,($E341).w
		bset.b  #$04,($B601).w
loc_000D48:
		rts
loc_000D4A:
		move.b  #$00,($B601).w
		move.b  #$00,($B602).w
		move.b  #$00,($B600).w
		move.w  #$0170,$0018(a0)
		move.w  #$0120,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_0354E6,$000a(a0)
		move.b  #$00,$0010(a0)
		move.b  #$6C,$0025(a0)
		jmp     sub_00419A(pc)
