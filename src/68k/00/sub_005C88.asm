; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005C88: 005C88-005CBA (confirmed: executed in the CDL runs)

sub_005C88:
		bset.b  #$07,$0002(a0)
		beq.s   loc_005CA2
		subq.b  #$01,$0030(a0)
		beq.w   sub_004120
		addi.l  #$00003000,$001C(a0)
		rts
loc_005CA2:
		move.l  #Anim_04030A,$000a(a0)
		move.b  #$02,$0012(a0)
		move.b  #$80,$0011(a0)
		bra.w   sub_00419A
