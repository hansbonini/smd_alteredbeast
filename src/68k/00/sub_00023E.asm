; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00023E: 00023E-000266 (confirmed: executed in the CDL runs)

sub_00023E:
		btst.b  #$00,$0025(a0)
		beq.s   loc_00024A
		addi.w  #$0048,d0
loc_00024A:
		move.w  d0,$000E(a0)
		lea     (Anim_07DF08).l,a1
		move.l  a1,$000A(a0)
		movea.l $00(a1,d0.w),a1
		move.b  $0001(a1),$0011(a0)
		jmp     sub_00419A(pc)
