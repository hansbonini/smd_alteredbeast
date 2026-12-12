; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0072F8: 0072F8-00735E (confirmed: executed in the CDL runs)

sub_0072F8:
		bsr.w   sub_00224C
		bne.w   loc_0073CC
		bsr.w   sub_00419A
		cmpi.b  #$05,$0010(a0)
		beq.s   loc_00730E
		rts
loc_00730E:
		bclr.b  #$01,$0002(a0)
		move.w  #$0038,d1
		bsr.w   sub_0062DA
		bne.w   loc_0074C2
		bsr.w   sub_00642E
		cmpi.b  #$01,d0
		beq.w   loc_00749C
		move.l  #$0000C000,d2
		move.w  #$0004,d3
		btst.b  #$02,$000F(a0)
		bne.s   loc_007348
		move.l  #$FFFF4000,d2
		move.w  #$0008,d3
loc_007348:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.b  #$03,$0001(a0)
		move.b  #$00,$0010(a0)
		rts
