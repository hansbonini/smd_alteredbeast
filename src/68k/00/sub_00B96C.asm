; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B96C: 00B96C-00B9EE (confirmed: executed in the CDL runs)

sub_00B96C:
		bra.w   sub_00B9EE
loc_00B970:
		move.b  ($B144).w,d0
		move.b  #$24,d1
		cmpi.b  #$E9,d0
		beq.s   loc_00B992
		move.b  #$28,d1
		cmpi.b  #$90,d0
		beq.s   loc_00B992
		move.b  #$2C,d1
		cmpi.b  #$F6,d0
		bne.s   loc_00B998
loc_00B992:
		move.b  d1,($B140).w
		bra.s   loc_00B9D8
loc_00B998:
		move.b  #$04,($B104).w
		cmpi.b  #$C0,($B144).w
		bne.s   loc_00B9BC
		bra.s   loc_00B9B6
loc_00B9A8:
		move.b  #$01,($B104).w
		cmpi.b  #$C0,($B146).w
		bne.s   loc_00B9BC
loc_00B9B6:
		move.w  ($FE16).w,($FE14).w
loc_00B9BC:
		move.b  ($FE07).w,($B121).w
		move.b  ($FE07).w,($B127).w
		move.w  ($FE04).w,($B12C).w
		jsr     sub_0048C0(pc)
		move.b  #$08,($B140).w
loc_00B9D8:
		bsr.w   sub_0046E4
		move.w  #$8230,($00C00004).l
		move.w  #$8407,($00C00004).l
		rts
