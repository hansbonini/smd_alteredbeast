; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005D2A: 005D2A-005D8A (confirmed: executed in the CDL runs)

sub_005D2A:
		subq.b  #$01,$003A(a0)
		bne.s   loc_005D36
		move.b  #$01,$0001(a0)
loc_005D36:
		rts
loc_005D38:
		bset.b  #$00,$0036(a0)
		beq.s   loc_005D54
		addi.l  #$00006000,$001C(a0)
		cmpi.w  #$0130,$0014(a0)
		bcc.w   sub_004120
		rts
loc_005D54:
		move.w  #$001C,d0
		move.l  #$FFFE8000,d2
		tst.b   d1
		beq.s   loc_005D6C
		move.w  #$0020,d0
		move.l  #$00018000,d2
loc_005D6C:
		move.w  d0,$000E(a0)
		move.b  #$00,$0010(a0)
		move.l  d2,$0020(a0)
		move.l  #$FFFD0000,$001C(a0)
		bsr.w   sub_0062BC
		jmp     loc_007754(pc)
