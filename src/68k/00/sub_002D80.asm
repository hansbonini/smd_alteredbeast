; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002D80: 002D80-002E24 (confirmed: executed in the CDL runs)

sub_002D80:
		bra.w   sub_003AC0
loc_002D84:
		ori.w   #$0003,$0002(a0)
		clr.b   $0010(a0)
		move.b  #$01,$0012(a0)
		cmpi.w  #$0006,$002A(a0)
		bne.s   loc_002DA4
		move.b  #$12,$0024(a0)
		bra.s   loc_002DAA
loc_002DA4:
		move.b  #$0D,$0024(a0)
loc_002DAA:
		move.b  #$0F,$0032(a0)
		bset.b  #$02,$0002(a0)
		bclr.b  #$01,$0002(a0)
		bclr.b  #$00,$0025(a0)
		bclr.b  #$02,$0003(a0)
		beq.w   loc_002C98
		bset.b  #$00,$0025(a0)
		bra.w   loc_002C98
loc_002DD6:
		cmpi.w  #$00B7,$0018(a0)
		bhi.s   loc_002DAA
		bset.b  #$02,$0003(a0)
		bra.s   loc_002DAA
loc_002DE6:
		btst.b  #$03,$0002(a0)
		beq.s   loc_002DFC
		moveq.l #$03,d7
		jsr     sub_004A82(pc)
		bset.b  #$06,$0003(a0)
		bra.s   loc_002E02
loc_002DFC:
		moveq.l #$E1,d7
		jsr     sub_004B1A(pc)
loc_002E02:
		ori.w   #$0003,$0002(a0)
		subi.w  #$0018,$0014(a0)
		bset.b  #$07,$0025(a0)
		move.l  #$FFFE0000,$001C(a0)
		move.b  #$0F,$0024(a0)
		bra.s   loc_002DD6
