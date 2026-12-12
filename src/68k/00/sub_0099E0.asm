; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0099E0: 0099E0-009B32 (confirmed: executed in the CDL runs)

sub_0099E0:
		bset.b  #$07,$0002(a0)
		beq.w   loc_009B08
		tst.b   $0001(a0)
		beq.s   loc_009A20
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_009A3E
		cmpi.b  #$02,$0001(a0)
		beq.s   loc_009A60
		cmpi.b  #$03,$0001(a0)
		beq.w   loc_009A94
		cmpi.b  #$04,$0001(a0)
		beq.w   loc_009AE8
		cmpi.b  #$05,$0001(a0)
		beq.w   loc_009ACC
		rts
loc_009A20:
		addi.l  #$00020000,$0018(a0)
		cmpi.w  #$0108,$0018(a0)
		bcs.s   loc_009A3C
		move.b  #$01,$0001(a0)
		move.b  #$30,$0030(a0)
loc_009A3C:
		rts
loc_009A3E:
		subq.b  #$01,$0030(a0)
		bne.s   loc_009A56
		tst.b   $0031(a0)
		bne.s   loc_009A58
		move.b  #$02,$0001(a0)
		bset.b  #$02,($B618).w
loc_009A56:
		rts
loc_009A58:
		bset.b  #$03,($B618).w
		rts
loc_009A60:
		addi.w  #$FFF0,$0018(a0)
		cmpi.w  #$FF30,($B616).w
		beq.s   loc_009A70
		rts
loc_009A70:
		move.b  #$03,$0001(a0)
		move.w  #$0000,$000E(a0)
		move.w  #$0140,$0018(a0)
		move.w  #$00D0,$0014(a0)
		move.l  #$FFFF0000,$0020(a0)
		bra.w   sub_00419A
loc_009A94:
		move.w  $0020(a0),d7
		add.w   d7,$0018(a0)
		cmpi.w  #$00D8,$0018(a0)
		bcc.s   loc_009ABC
		tst.b   $0031(a0)
		bne.s   loc_009ABE
		move.b  #$01,$0031(a0)
		move.b  #$05,$0001(a0)
		move.b  #$18,$0030(a0)
loc_009ABC:
		rts
loc_009ABE:
		move.b  #$01,$0001(a0)
		move.b  #$48,$0030(a0)
		rts
loc_009ACC:
		subq.b  #$01,$0030(a0)
		bne.s   loc_009AE6
		move.b  #$04,$0001(a0)
		cmpi.w  #$00E0,$0018(a0)
		bcs.s   loc_009AE6
		move.b  #$03,$0001(a0)
loc_009AE6:
		rts
loc_009AE8:
		addq.w  #$0008,$0018(a0)
		addi.w  #$FFFC,$0014(a0)
		cmpi.w  #$00C0,$0014(a0)
		bcc.s   loc_009B06
		move.b  #$05,$0001(a0)
		move.b  #$18,$0030(a0)
loc_009B06:
		rts
loc_009B08:
		move.w  #$00D0,$0018(a0)
		move.w  #$00C0,$0014(a0)
		move.l  #Anim_0601DE,$000a(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0004,$000E(a0)
		move.b  #$00,$0001(a0)
		jmp     sub_00419A(pc)
