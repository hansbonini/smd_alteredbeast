; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0091B2: 0091B2-009216 (confirmed: executed in the CDL runs)

sub_0091B2:
		bset.b  #$04,($B605).w
		beq.s   loc_00922E
		move.b  ($B145).w,d0
		andi.b  #$70,d0
		bne.s   loc_0091DC
		move.b  ($B147).w,d0
		andi.b  #$70,d0
		bne.s   loc_0091DC
		subq.w  #$0001,($B60E).w
		beq.s   loc_0091DC
		jsr     sub_0092B6(pc)
		jmp     sub_00A81A(pc)
loc_0091DC:
		cmpi.w  #$0004,($FE14).w
		bne.s   loc_0091F2
		move.b  #$14,($B140).w
		move.w  #$0000,($FE14).w
		bra.s   loc_0091FC
loc_0091F2:
		move.b  #$08,($B140).w
		addq.w  #$0001,($FE14).w
loc_0091FC:
		move.b  #$00,($B605).w
		move.b  #$00,($B610).w
		move.w  #$0000,($B60E).w
		move.b  #$00,($B611).w
		rts
