; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0051EC: 0051EC-00522E (confirmed: executed in the CDL runs)

sub_0051EC:
		subq.b  #$01,$0031(a0)
		beq.s   loc_0051F4
		rts
loc_0051F4:
		move.l  #$00000000,$001C(a0)
		move.w  #$0130,$0014(a0)
		andi.l  #$FFFF0000,$0014(a0)
		move.l  #$FFFFC000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_00521E
		move.l  #$00004000,d1
loc_00521E:
		move.b  #$03,$0001(a0)
		move.l  d1,$0020(a0)
		jmp     (sub_00419A).l
