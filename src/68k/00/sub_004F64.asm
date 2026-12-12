; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004F64: 004F64-004FFC (confirmed: executed in the CDL runs)

sub_004F64:
		move.b  #$02,$0001(a0)
		move.w  #$0008,$000E(a0)
		move.b  #$08,$0011(a0)
		move.b  #$02,$0012(a0)
		move.b  #$00,$0010(a0)
		move.l  #$00020000,$0020(a0)
		bra.w   sub_00419A
loc_004F8E:
		addq.b  #$01,($B621).w
		lea     ($E340).w,a1
		move.b  #$0A,$0000(a1)
		bset.b  #$07,$0002(a1)
		move.l  #$FFFFC000,$0020(a1)
		move.b  #$02,$0011(a1)
		move.b  #$02,$0012(a1)
		move.b  #$20,$0030(a1)
		move.l  #Anim_03F110,$000a(a1)
		move.b  #$01,$0001(a1)
		move.b  #$00,$0033(a1)
		move.b  #$08,$0034(a1)
		move.l  $0014(a0),$0014(a1)
		move.l  $0018(a0),$0018(a1)
		move.b  $002A(a0),$002A(a1)
		move.w  #$0004,$000E(a1)
		movea.l a0,a2
		movea.l a1,a0
		bsr.w   sub_00419A
		movea.l a2,a0
		bra.w   sub_004120
