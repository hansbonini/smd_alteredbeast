; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AA7A: 00AA7A-00AB0C (confirmed: executed in the CDL runs)

sub_00AA7A:
		move.w  ($B144).w,d0
		or.w    ($B146).w,d0
		btst.l  #$07,d0
		beq.s   loc_00AA90
		move.b  #$04,($B140).w
		rts
loc_00AA90:
		moveq.l #$00,d2
		move.b  ($B184).w,d0
		move.w  ($B184).w,d1
		subq.b  #$01,d0
		bne.s   loc_00AABC
		movea.l ($B180).w,a0
		tst.b   (a0)
		bne.s   loc_00AAAE
		move.b  #$00,($B140).w
		rts
loc_00AAAE:
		move.b  (a0),d0
		move.w  d1,d2
		move.w  (a0)+,d1
		move.l  a0,($B180).w
		eor.w   d1,d2
		and.w   d1,d2
loc_00AABC:
		move.b  d2,($B145).w
		move.w  d1,($B184).w
		move.b  d0,($B184).w
		move.b  d1,($B144).w
		moveq.l #$00,d2
		move.b  ($B18A).w,d0
		move.w  ($B18A).w,d1
		subq.b  #$01,d0
		bne.s   loc_00AAF8
		movea.l ($B186).w,a0
		tst.b   (a0)
		bne.s   loc_00AAEA
		move.b  #$00,($B140).w
		rts
loc_00AAEA:
		move.b  (a0),d0
		move.w  d1,d2
		move.w  (a0)+,d1
		move.l  a0,($B186).w
		eor.w   d1,d2
		and.w   d1,d2
loc_00AAF8:
		move.b  d2,($B147).w
		move.w  d1,($B18A).w
		move.b  d0,($B18A).w
		move.b  d1,($B146).w
		bra.w   sub_00AF0C
