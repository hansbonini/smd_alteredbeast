; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005CBA: 005CBA-005CFC (confirmed: executed in the CDL runs)

sub_005CBA:
		bset.b  #$07,$0002(a0)
		beq.w   loc_005F72
		bsr.w   sub_00419A
		cmpi.b  #$05,$0001(a0)
		beq.w   loc_005D38
		bsr.w   sub_00224C
		cmpi.b  #$03,d0
		bne.s   loc_005CF0
		bsr.w   sub_005D10
		move.b  #$05,$0001(a0)
		bclr.b  #$00,$0036(a0)
		bra.w   loc_005D38
loc_005CF0:
		lea     (sub_005CFC).l,a1
		jmp     (loc_0062CE).l
