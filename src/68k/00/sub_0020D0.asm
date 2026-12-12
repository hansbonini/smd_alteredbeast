; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0020D0: 0020D0-002128 (traced: reached by the static sweep)

sub_0020D0:
		bset.b  #$07,$0002(a0)
		beq.w   loc_0020F2
		jsr     sub_00419A(pc)
		cmpi.b  #$02,$0010(a0)
		beq.s   loc_0020E8
		rts
loc_0020E8:
		move.w  #$0000,($B614).w
		jmp     sub_004120(pc)
loc_0020F2:
		move.w  ($E358).w,$0018(a0)
		move.w  ($E354).w,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_0389E2,$000a(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$00,$0001(a0)
		move.b  #$08,$0012(a0)
		move.b  #$08,$0011(a0)
		jmp     sub_00419A(pc)
