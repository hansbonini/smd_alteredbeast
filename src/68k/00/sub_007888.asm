; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007888: 007888-0078F6 (confirmed: executed in the CDL runs)

sub_007888:
		jsr     (sub_00224C).l
		beq.s   loc_007896
		subq.b  #$03,d0
		beq.w   sub_0079FE
loc_007896:
		bsr.w   sub_00419A
		tst.b   $0036(a0)
		bne.s   loc_0078A2
		rts
loc_0078A2:
		tst.b   $0035(a0)
		beq.s   loc_0078AE
		subq.b  #$01,$0035(a0)
		rts
loc_0078AE:
		move.l  #$00002000,d1
		btst.b  #$07,$0021(a0)
		bne.s   loc_0078C2
		move.l  #$FFFFE000,d1
loc_0078C2:
		add.l   d1,$0020(a0)
		beq.s   loc_0078CA
		rts
loc_0078CA:
		move.w  #$0018,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_0078DA
		move.w  #$0014,d1
loc_0078DA:
		move.w  d1,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0001(a0)
		move.b  #$20,$0034(a0)
		subq.b  #$01,$0036(a0)
		rts
