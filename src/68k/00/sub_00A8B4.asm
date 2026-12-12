; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A8B4: 00A8B4-00A8E8 (confirmed: executed in the CDL runs)

sub_00A8B4:
		bset.b  #$07,($B141).w
		bne.s   loc_00A8BE
		bsr.s   sub_00A8E8
loc_00A8BE:
		jsr     sub_00B074(pc)
		jsr     sub_004386(pc)
		cmpi.b  #$FF,($B140).w
		beq.s   loc_00A8E4
		cmpi.b  #$04,($B140).w
		beq.s   loc_00A8E4
		cmpi.b  #$00,($B140).w
		beq.s   loc_00A8E4
		move.b  #$FF,($B140).w
loc_00A8E4:
		jmp     sub_00A81A(pc)
