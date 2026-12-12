; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003AC0: 003AC0-003B44 (confirmed: executed in the CDL runs)

sub_003AC0:
		btst.b  #$07,$0003(a0)
		bne.s   loc_003AD2
		andi.w  #$FFBC,$0002(a0)
		bra.w   loc_0030CC
loc_003AD2:
		bclr.b  #$01,$0003(a0)
		move.w  ($B190).w,d0
		cmpi.w  #$0006,$002A(a0)
		beq.s   loc_003B16
		btst.b  #$07,$0025(a0)
		beq.s   loc_003AF2
		jsr     sub_003B46(pc)
		bra.s   loc_003AF6
loc_003AF2:
		clr.l   $001C(a0)
loc_003AF6:
		btst.l  #$0A,d0
		beq.s   loc_003B06
		bset.b  #$00,$0025(a0)
		bra.w   sub_00315C
loc_003B06:
		btst.l  #$0B,d0
		beq.s   loc_003B12
		bclr.b  #$00,$0025(a0)
loc_003B12:
		bra.w   sub_00315C
loc_003B16:
		andi.b  #$81,$0002(a0)
		clr.l   $001C(a0)
		btst.l  #$0A,d0
		beq.s   loc_003B32
		bset.b  #$00,$0025(a0)
		moveq.l #$08,d0
		jmp     sub_003CA4(pc)
loc_003B32:
		btst.l  #$0B,d0
		beq.s   loc_003B3E
		bclr.b  #$00,$0025(a0)
loc_003B3E:
		moveq.l #$08,d0
		jmp     sub_003CA4(pc)
