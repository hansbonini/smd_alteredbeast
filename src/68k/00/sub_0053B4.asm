; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0053B4: 0053B4-005406 (confirmed: executed in the CDL runs)

sub_0053B4:
		bsr.w   sub_005464
		bsr.w   sub_00224C
		beq.s   loc_0053C4
		cmpi.b  #$01,d0
		bne.s   loc_005392
loc_0053C4:
		subq.b  #$01,$0030(a0)
		bne.w   sub_00419A
		move.b  #$05,$0001(a0)
		move.w  #$002C,$000E(a0)
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		move.b  #$00,$0010(a0)
		move.b  #$18,$0030(a0)
		bset.b  #$01,$0002(a0)
		jsr     (sub_00419A).l
		moveq.l #$C2,d7
		jsr     (sub_004AF2).l
		rts
