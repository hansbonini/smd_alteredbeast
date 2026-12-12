; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00917C: 00917C-0091B2 (confirmed: executed in the CDL runs)

sub_00917C:
		bset.b  #$07,$0002(a0)
		beq.s   loc_00918E
		subq.w  #$0001,$0030(a0)
		beq.w   sub_004120
		rts
loc_00918E:
		move.b  #$60,$0013(a0)
		bset.b  #$00,$0002(a0)
		move.w  #$00C0,$0030(a0)
		move.l  #Anim_052FA0,$000a(a0)
		move.w  #$0000,$000E(a0)
		jmp     sub_00419A(pc)
