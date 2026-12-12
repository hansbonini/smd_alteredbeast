; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001248: 001248-001286 (traced: reached by the static sweep)

sub_001248:
		bset.b  #$00,$0030(a0)
		beq.s   loc_001268
		bsr.w   sub_00117A
		subq.b  #$01,$0031(a0)
		bne.s   loc_001266
		move.b  #$04,$0001(a0)
		andi.b  #$FE,$0030(a0)
loc_001266:
		rts
loc_001268:
		move.b  #$08,$0012(a0)
		move.b  #$28,$0031(a0)
		move.l  #$00000000,$0020(a0)
		move.w  #$0000,$000E(a0)
		bra.w   sub_00419A
