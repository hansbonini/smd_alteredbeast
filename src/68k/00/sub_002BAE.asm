; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002BAE: 002BAE-002CF4 (confirmed: executed in the CDL runs)

sub_002BAE:
		cmpi.b  #$21,$0024(a0)
		beq.w   sub_003A7E
		cmpa.w  #$D040,a0
		bne.s   loc_002BD2
		move.w  ($B146).w,d0
		btst.b  #$02,($B104).w
		beq.s   loc_002BE4
		move.b  #$21,$0024(a0)
		bra.s   loc_002BE4
loc_002BD2:
		move.w  ($B144).w,d0
		btst.b  #$01,($B104).w
		beq.s   loc_002BE4
		move.b  #$21,$0024(a0)
loc_002BE4:
		move.w  d0,($B190).w
		clr.l   $0020(a0)
		tst.b   $0024(a0)
		beq.w   sub_002FDE
		cmpi.w  #$01AA,$0014(a0)
		bls.s   loc_002C0A
		cmpi.b  #$19,$0024(a0)
		bcs.w   loc_002F2A
		clr.l   $001C(a0)
loc_002C0A:
		btst.b  #$07,$0003(a0)
		beq.s   loc_002C1E
		move.b  #$23,$0024(a0)
		bset.b  #$00,$0003(a0)
loc_002C1E:
		btst.b  #$04,$0003(a0)
		beq.s   loc_002C52
		subq.b  #$01,$0034(a0)
		beq.s   loc_002C48
		btst.b  #$00,$0034(a0)
		bne.s   loc_002C4E
		lea     Palette_0040A8(pc),a6
		cmpa.w  #$D000,a0
		beq.s   loc_002C42
		lea     Palette_0040BE(pc),a6
loc_002C42:
		jsr     sub_0047B0(pc)
		bra.s   loc_002C52
loc_002C48:
		andi.b  #$EC,$0003(a0)
loc_002C4E:
		bsr.w   sub_00301E
loc_002C52:
		btst.b  #$02,$0002(a0)
		bne.s   loc_002C98
		btst.b  #$04,$0002(a0)
		beq.w   loc_002C72
		btst.b  #$06,$0002(a0)
		bne.w   loc_002DE6
		bra.w   loc_002D84
loc_002C72:
		bclr.b  #$05,$0002(a0)
		beq.s   loc_002C98
		ori.w   #$0403,$0002(a0)
		bset.b  #$07,$0025(a0)
		move.l  #$FFFF0000,$001C(a0)
		move.b  #$0E,$0024(a0)
		bra.w   loc_002DD6
loc_002C98:
		moveq.l #$00,d0
		move.b  $0024(a0),d0
		asl.w   #$02,d0
		jsr     sub_002CF4(pc,d0.w)
		tst.l   $0020(a0)
		bne.s   loc_002CF0
		cmpi.w  #$00A8,$0018(a0)
		bhi.s   loc_002CE4
		jsr     sub_003BFE(pc)
		bne.s   loc_002CD2
		or.w    d5,d5
		beq.s   loc_002CD2
		btst.b  #$04,$0002(a0)
		bne.s   loc_002CD8
		bset.b  #$02,$0025(a0)
		bne.s   loc_002CD8
		jsr     sub_003240(pc)
		bra.s   loc_002CD8
loc_002CD2:
		bclr.b  #$02,$0025(a0)
loc_002CD8:
		move.l  ($B210).w,d0
		neg.l   d0
		move.l  d0,$0020(a0)
		bra.s   loc_002CF0
loc_002CE4:
		move.l  ($B214).w,d0
		sub.l   ($B210).w,d0
		move.w  d0,$001A(a0)
loc_002CF0:
		jmp     loc_0025A0(pc)
