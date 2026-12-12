; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00541C: 00541C-005464 (confirmed: executed in the CDL runs)

sub_00541C:
		bsr.w   sub_005464
		subq.b  #$01,$0030(a0)
		bne.w   sub_00419A
		move.l  #$FFFFC000,d1
		move.w  #$000C,d2
		btst.b  #$02,$000F(a0)
		bne.s   loc_005444
		move.l  #$00004000,d1
		move.w  #$0010,d2
loc_005444:
		move.b  #$03,$0001(a0)
		move.l  d1,$0020(a0)
		move.w  d2,$000E(a0)
		move.b  #$10,$0011(a0)
		move.b  #$10,$0012(a0)
		jmp     (sub_00419A).l
