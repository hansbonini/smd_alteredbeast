; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AD64: 00AD64-00ADA4 (confirmed: executed in the CDL runs)

sub_00AD64:
		bset.b  #$07,($B141).w
		beq.s   sub_00ADA4
		jsr     sub_00B074(pc)
		jsr     sub_004C7A(pc)
		jsr     sub_004386(pc)
		btst.b  #$00,($FE18).w
		beq.s   loc_00AD8C
		bclr.b  #$03,($D002).w
		bclr.b  #$03,($D042).w
loc_00AD8C:
		move.b  ($B104).w,d0
		andi.w  #$0006,d0
		cmpi.w  #$0006,d0
		bne.s   loc_00ADA0
		move.b  #$1C,($B140).w
loc_00ADA0:
		jmp     sub_00A81A(pc)
