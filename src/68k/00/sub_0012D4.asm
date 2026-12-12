; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0012D4: 0012D4-0012FA (traced: reached by the static sweep)

sub_0012D4:
		bset.b  #$00,$0030(a0)
		beq.s   loc_0012F2
		bsr.s   sub_0012FA
		subq.b  #$01,$0031(a0)
		bne.s   loc_0012F0
		move.b  #$02,$0001(a0)
		andi.b  #$FE,$0030(a0)
loc_0012F0:
		rts
loc_0012F2:
		move.b  #$B0,$0031(a0)
		rts
