; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C156: 00C156-00C1C6 (confirmed: executed in the CDL runs)

sub_00C156:
		bset.b  #$07,($B141).w
		beq.w   loc_00C1B8
		move.w  ($B144).w,d0
		btst.l  #$07,d0
		bne.w   loc_00BECA
		lea     ($B192).w,a0
		btst.l  #$03,d0
		bne.s   loc_00C19E
		btst.l  #$02,d0
		bne.s   loc_00C1A2
		btst.l  #$01,d0
		beq.s   loc_00C18C
		addq.w  #$0001,(a0)
		cmpi.w  #$0004,(a0)
		bls.s   loc_00C18C
		clr.w   (a0)
loc_00C18C:
		btst.l  #$00,d0
		beq.s   loc_00C19A
		subq.w  #$0001,(a0)
		bpl.s   loc_00C19A
		move.w  #$0004,(a0)
loc_00C19A:
		jmp     sub_00A81A(pc)
loc_00C19E:
		moveq.l #$01,d1
		bra.s   loc_00C1A4
loc_00C1A2:
		moveq.l #$FF,d1
loc_00C1A4:
		move.w  (a0),d2
		lea     ($FE08).w,a1
		add.w   d2,d2
		add.w   d1,$00(a1,d2.w)
		andi.w  #$0003,$00(a1,d2.w)
		bra.s   loc_00C19A
loc_00C1B8:
		bsr.w   sub_00BF3E
		bsr.w   sub_0046DC
		andi.w  #$F8FF,sr
		rts
