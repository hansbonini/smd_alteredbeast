; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004EFA: 004EFA-004F58 (confirmed: executed in the CDL runs)

sub_004EFA:
		subq.b  #$01,$0033(a0)
		beq.s   loc_004F02
		rts
loc_004F02:
		bset.b  #$00,($B15E).w
		bsr.w   sub_004120
		move.b  #$20,d1
		cmpi.w  #$0000,($FE14).w
		beq.s   loc_004F46
		move.b  #$22,d1
		cmpi.w  #$0002,($FE14).w
		beq.s   loc_004F46
		move.b  #$23,d1
		cmpi.w  #$0003,($FE14).w
		beq.s   loc_004F46
		move.b  #$24,d1
		cmpi.w  #$0004,($FE14).w
		beq.s   loc_004F46
		move.b  #$26,d1
		move.b  #$21,($E380).w
loc_004F46:
		move.b  d1,($E340).w
		move.w  #$0000,($B196).w
		moveq.l #$81,d7
		jmp     (sub_004AC6).l
