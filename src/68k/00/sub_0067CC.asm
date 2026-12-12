; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0067CC: 0067CC-0068D0 (confirmed: executed in the CDL runs)

sub_0067CC:
		move.w  $000E(a0),d2
		movea.l $000A(a0),a1
		movea.l $00(a1,d2.w),a1
		jmp     (loc_0041C2).l
loc_0067DE:
		subq.b  #$01,$0030(a0)
		beq.s   loc_0067EC
		move.b  #$00,$0010(a0)
		bra.s   sub_0067CC
loc_0067EC:
		move.b  #$60,$0030(a0)
		move.b  #$01,$0010(a0)
		bra.w   loc_006806
loc_0067FC:
		move.b  #$03,$0010(a0)
		bra.w   loc_006806
loc_006806:
		bsr.s   sub_0067CC
		bset.b  #$01,$0002(a0)
		move.l  #$FFFE0000,$001C(a0)
		move.l  #$FFFD0000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_00682A
		move.l  #$00030000,d1
loc_00682A:
		move.l  d1,$0020(a0)
		rts
loc_006830:
		bsr.w   sub_00642E
		cmpi.b  #$01,d0
		bne.s   loc_00683E
		neg.l   $0020(a0)
loc_00683E:
		addi.l  #$00002000,$001C(a0)
		move.b  $0031(a0),d1
		beq.s   loc_00684E
		rts
loc_00684E:
		btst.b  #$07,$001D(a0)
		beq.s   loc_006860
		move.b  #$01,$0010(a0)
		bra.w   sub_0067CC
loc_006860:
		move.b  #$02,$0010(a0)
		bra.w   sub_0067CC
loc_00686A:
		move.l  #$FFFE8000,d2
		move.w  #$0010,d3
		move.b  d1,d1
		beq.s   loc_006882
		move.l  #$00018000,d2
		move.w  #$000C,d3
loc_006882:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		bsr.w   sub_0068D0
		bsr.w   sub_0062BC
		moveq.l #$B6,d7
		jsr     (sub_004AF2).l
		addi.w  #$FFEC,$0014(a0)
		move.l  #$FFFE0000,$001C(a0)
		move.b  #$00,$0010(a0)
		move.b  #$01,$002E(a0)
		move.b  #$20,$0030(a0)
		cmpi.b  #$00,$002A(a0)
		bne.w   sub_0067CC
		move.l  #$00000000,$0020(a0)
		bra.w   sub_0067CC
