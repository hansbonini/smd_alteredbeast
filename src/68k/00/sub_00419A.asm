; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00419A: 00419A-0041D2 (confirmed: executed in the CDL runs)

sub_00419A:
		move.w  $000E(a0),d0
		movea.l $000A(a0),a1
		movea.l $00(a1,d0.w),a1
loc_0041A6:
		subq.b  #$01,$0012(a0)
		bne.s   loc_0041C2
		move.b  $0011(a0),$0012(a0)
		addq.b  #$01,$0010(a0)
		move.b  $0010(a0),d0
		cmp.b   (a1),d0
		bcs.s   loc_0041C2
		clr.b   $0010(a0)
loc_0041C2:
		moveq.l #$00,d0
		move.b  $0010(a0),d0
		asl.w   #$02,d0
		move.l  $02(a1,d0.w),$0006(a0)
		rts
