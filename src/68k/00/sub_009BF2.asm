; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009BF2: 009BF2-009C7A (confirmed: executed in the CDL runs)

sub_009BF2:
		bset.b  #$07,$0002(a0)
		beq.w   loc_009C20
		move.l  #$00000000,$001C(a0)
		move.w  #$00C0,d3
		tst.b   $0036(a0)
		beq.s   loc_009C12
		move.w  #$00D0,d3
loc_009C12:
		move.w  d3,$0014(a0)
		subq.w  #$0001,$0034(a0)
		beq.w   sub_004120
		rts
loc_009C20:
		moveq.l #$00,d0
		move.b  $0030(a0),d0
		lsl.w   #$03,d0
		addi.w  #$00D0,d0
		moveq.l #$00,d2
		move.w  #$00C0,d1
		moveq.l #$00,d3
		btst.b  #$05,($B622).w
		beq.s   loc_009C48
		move.b  #$01,d3
		move.w  #$00D0,d1
		move.w  #$FFD0,d2
loc_009C48:
		move.b  d3,$0036(a0)
		add.w   d2,d0
		move.w  d0,$0018(a0)
		move.w  d1,$0014(a0)
		move.l  #Anim_052FA0,$000a(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$00,$0001(a0)
		move.w  #$0110,$0034(a0)
		move.b  #$a0,$0013(a0)
		jmp     sub_00419A(pc)
