; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00560E: 00560E-005660 (confirmed: executed in the CDL runs)

sub_00560E:
		subq.b  #$01,$0030(a0)
		bne.w   sub_00419A
		move.b  #$05,$0001(a0)
		move.b  #$00,$0010(a0)
		addq.w  #$0008,$000E(a0)
		move.l  #$FFFD0000,d1
		move.l  #$01B00000,d2
		btst.b  #$02,$000F(a0)
		bne.s   loc_005646
		move.l  #$00030000,d1
		move.l  #$00200000,d2
loc_005646:
		move.l  d1,$001C(a0)
		move.l  d2,$0014(a0)
		bset.b  #$01,$0002(a0)
		move.b  #$02,$0012(a0)
		jmp     (sub_00419A).l
