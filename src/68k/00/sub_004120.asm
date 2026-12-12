; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004120: 004120-004180 (confirmed: executed in the CDL runs)

sub_004120:
		cmpi.b  #$88,($B141).w
		bne.s   loc_004134
		cmpa.w  #$D000,a0
		beq.s   loc_004110
		cmpa.w  #$D040,a0
		beq.s   loc_004110
loc_004134:
		cmpa.w  #$D380,a0
		bcs.s   loc_004166
		cmpa.w  #$E340,a0
		bcc.s   loc_004166
		tst.b   $0026(a0)
		beq.s   loc_004150
		subq.b  #$01,($B15D).w
		bpl.s   loc_004150
		clr.b   ($B15D).w
loc_004150:
		move.w  ($B14E).w,d6
		andi.w  #$00FE,d6
		lea     ($B700).w,a6
		move.w  a0,$00(a6,d6.w)
		addq.b  #$02,d6
		move.w  d6,($B14E).w
loc_004166:
		movea.w a0,a6
		moveq.l #$0F,d6
		moveq.l #$00,d7
loc_00416C:
		move.l  d7,(a6)+
		dbf     d6,loc_00416C
		move.b  #$01,$0012(a0)
		move.w  #$0001,$0018(a0)
		rts
