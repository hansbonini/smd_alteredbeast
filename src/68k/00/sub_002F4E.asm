; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002F4E: 002F4E-002FDE (confirmed: executed in the CDL runs)

sub_002F4E:
		clr.l   $001C(a0)
		bclr.b  #$03,$0002(a0)
		bclr.b  #$06,$0003(a0)
		cmpa.w  #$D040,a0
		beq.s   loc_002F78
		ori.b   #$28,($B15C).w
		subq.b  #$01,($B120).w
		bne.s   loc_002F98
		bset.b  #$01,($B104).w
		bra.s   loc_002F8A
loc_002F78:
		ori.b   #$50,($B15C).w
		subq.b  #$01,($B126).w
		bne.s   loc_002F98
		bset.b  #$02,($B104).w
loc_002F8A:
		clr.b   $0010(a0)
		move.b  #$21,$0024(a0)
		jmp     sub_003A7E(pc)
loc_002F98:
		move.b  ($FE07).w,-$00F0(a0)
		ori.b   #$13,$0003(a0)
		move.b  #$3C,$0034(a0)
		move.w  #$0100,$0018(a0)
		move.w  #$00C0,d0
		sub.w   ($B172).w,d0
		move.w  d0,$0014(a0)
		moveq.l #$F8,d0
		move.w  ($B172).w,d1
		jsr     sub_00063A(pc)
		move.b  ($B170).w,d0
loc_002FCA:
		cmp.b   (a1),d0
		bcs.w   loc_0030CC
		addi.w  #$0010,$0014(a0)
		adda.l  #$00000040,a1
		bra.s   loc_002FCA
