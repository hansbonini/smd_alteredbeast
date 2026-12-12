; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A9B2: 00A9B2-00AA4A (confirmed: executed in the CDL runs)

sub_00A9B2:
		bset.b  #$07,($B141).w
		beq.s   loc_00A9CA
		jsr     sub_00B074(pc)
		jsr     sub_004C7A(pc)
		jsr     sub_004386(pc)
		jmp     sub_00A81A(pc)
loc_00A9CA:
		addq.w  #$0001,($FE12).w
		move.w  ($FE12).w,d0
		andi.w  #$0003,d0
		bne.s   loc_00A9E0
		move.b  #$18,($B140).w
		rts
loc_00A9E0:
		asl.w   #$04,d0
		lea     DemoTable-$10(pc,d0.w),a1
		move.w  (a1)+,($FE14).w
		move.w  (a1)+,($B174).w
		move.l  (a1)+,($B180).w
		move.l  (a1)+,($B186).w
		move.w  #$0100,($B184).w
		move.w  #$0100,($B18A).w
		bset.b  #$00,($B18E).w
		move.b  #$81,($B104).w
		move.l  a1,-(a7)
		jsr     sub_00ADA4(pc)
		movea.l (a7)+,a1
		clr.b   ($D024).w
		clr.b   ($D064).w
		move.w  (a1),($D02A).w
		move.w  (a1)+,($D06A).w
		move.b  #$FF,($B15C).w
		move.b  #$0C,($CF10).w
		move.b  #$0C,($CF50).w
		move.b  #$03,($B120).w
		move.b  #$03,($B126).w
		clr.w   ($B12C).w
		rts
