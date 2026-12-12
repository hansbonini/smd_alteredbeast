; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BF80: 00BF80-00BFC8 (confirmed: executed in the CDL runs)

sub_00BF80:
		bset.b  #$07,($B141).w
		beq.w   loc_00C040
		move.w  ($B144).w,d0
		btst.l  #$07,d0
		bne.w   loc_00BECA
		btst.l  #$03,d0
		beq.s   loc_00BFA0
		bsr.s   sub_00BFC8
		bra.s   loc_00BFBE
loc_00BFA0:
		btst.l  #$02,d0
		beq.s   loc_00BFAA
		bsr.s   sub_00BFCC
		bra.s   loc_00BFBE
loc_00BFAA:
		btst.l  #$00,d0
		beq.s   loc_00BFB4
		subq.w  #$0001,($B192).w
loc_00BFB4:
		btst.l  #$01,d0
		beq.s   loc_00BFBE
		addq.w  #$0001,($B192).w
loc_00BFBE:
		andi.w  #$0003,($B192).w
		jmp     sub_00A81A(pc)
