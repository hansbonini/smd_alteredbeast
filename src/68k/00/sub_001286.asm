; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001286: 001286-0012D4 (traced: reached by the static sweep)

sub_001286:
		bset.b  #$00,$0030(a0)
		beq.s   loc_0012A6
		bsr.w   sub_00117A
		subq.b  #$01,$0031(a0)
		bne.s   loc_0012A4
		move.b  #$02,$0001(a0)
		andi.b  #$FE,$0030(a0)
loc_0012A4:
		rts
loc_0012A6:
		addq.b  #$01,$0032(a0)
		move.b  $0032(a0),$0010(a0)
		move.b  #$08,$0031(a0)
		move.w  #$0004,$000E(a0)
		moveq.l #$00,d0
		cmpi.w  #$01C8,$0018(a0)
		bcc.s   loc_0012CC
		move.l  #$00020000,d0
loc_0012CC:
		move.l  d0,$0020(a0)
		bra.w   sub_00419A
