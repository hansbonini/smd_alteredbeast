; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AB0C: 00AB0C-00AB86 (confirmed: executed in the CDL runs)

sub_00AB0C:
		bset.b  #$07,($B141).w
		bne.s   loc_00AB16
		bsr.s   sub_00AB86
loc_00AB16:
		tst.b   ($B628).w
		beq.s   loc_00AB38
		tst.w   ($B626).w
		beq.s   loc_00AB28
		subq.w  #$0001,($B626).w
		bne.s   loc_00AB3C
loc_00AB28:
		tst.b   ($B145).w
		bne.s   loc_00AB44
		tst.b   ($B147).w
		bne.s   loc_00AB44
		bra.w   loc_00AB3C
loc_00AB38:
		bsr.w   sub_00ABE0
loc_00AB3C:
		jsr     sub_004386(pc)
		jmp     sub_00A81A(pc)
loc_00AB44:
		move.b  #$00,($B623).w
		move.l  #$00000000,($B624).w
		move.b  #$00,($B628).w
		addq.w  #$0001,($FE04).w
		cmpi.w  #$0002,($FE04).w
		bls.s   loc_00AB6A
		move.w  #$0002,($FE04).w
loc_00AB6A:
		move.w  ($FE04).w,($B12C).w
		clr.w   ($FE14).w
		clr.w   ($FE16).w
		bclr.b  #$06,($B104).w
		move.b  #$08,($B140).w
		rts
