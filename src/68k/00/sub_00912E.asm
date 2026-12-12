; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00912E: 00912E-00917C (confirmed: executed in the CDL runs)

sub_00912E:
		bset.b  #$07,$0002(a0)
		beq.s   loc_00914C
		cmpi.b  #$06,$0010(a0)
		beq.s   loc_009142
		jmp     sub_00419A(pc)
loc_009142:
		subq.b  #$01,$0030(a0)
		beq.w   sub_004120
		rts
loc_00914C:
		move.b  #$03,$0030(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_052F00,$000a(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$03,$0012(a0)
		move.b  #$03,$0011(a0)
		jmp     sub_00419A(pc)
