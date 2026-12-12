; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00388C: 00388C-003942 (confirmed: executed in the CDL runs)

sub_00388C:
		bclr.b  #$01,$0002(a0)
		cmpa.w  #$D040,a0
		beq.s   loc_0038DC
		cmpi.w  #$00B0,$0018(a0)
		bls.s   loc_0038EC
		cmpi.w  #$00B4,$0018(a0)
		bcs.s   loc_003902
loc_0038A8:
		move.w  #$0400,($B190).w
		cmpi.w  #$0006,$002A(a0)
		bne.s   loc_0038C8
		ori.w   #$0200,($B190).w
loc_0038BC:
		bsr.w   sub_003168
		move.b  #$19,$0024(a0)
		rts
loc_0038C8:
		btst.b  #$07,$0025(a0)
		beq.s   loc_0038BC
		bsr.w   sub_0033EA
		move.b  #$19,$0024(a0)
		rts
loc_0038DC:
		cmpi.w  #$0104,$0018(a0)
		bhi.s   loc_0038A8
		cmpi.w  #$0100,$0018(a0)
		bhi.s   loc_003902
loc_0038EC:
		move.w  #$0800,($B190).w
		cmpi.w  #$0006,$002A(a0)
		bne.s   loc_0038C8
		ori.w   #$0200,($B190).w
		bra.s   loc_0038BC
loc_003902:
		bclr.b  #$00,$0025(a0)
		cmpi.w  #$0006,$002A(a0)
		beq.s   loc_00391C
		btst.b  #$07,$0025(a0)
		beq.s   loc_00392E
		jmp     sub_003B46(pc)
loc_00391C:
		move.w  #$0200,($B190).w
		jsr     sub_003168(pc)
		tst.l   $001C(a0)
		beq.s   loc_00392E
loc_00392C:
		rts
loc_00392E:
		btst.b  #$07,$0025(a0)
		bne.s   loc_00392C
		move.b  #$1A,$0024(a0)
		moveq.l #$48,d0
		jmp     sub_003CD8(pc)
