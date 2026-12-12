; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003BB6: 003BB6-003BFE (confirmed: executed in the CDL runs)

sub_003BB6:
		jsr     sub_00642E(pc)
		subq.b  #$01,d0
		bmi.s   loc_003BF0
		beq.s   loc_003BF0
		move.w  $0014(a1),d0
		cmpi.b  #$1D,(a1)
		bne.s   loc_003BDE
		cmpi.w  #$0004,$000E(a1)
		bls.s   loc_003BD8
		subi.w  #$0020,d0
		bra.s   loc_003BE2
loc_003BD8:
		subi.w  #$0030,d0
		bra.s   loc_003BE2
loc_003BDE:
		subi.w  #$0040,d0
loc_003BE2:
		move.w  d0,$0014(a0)
		ori.b   #$01,ccr
		andi.b  #$01,ccr
		rts
loc_003BF0:
		moveq.l #$F0,d0
		move.w  ($B172).w,d1
		moveq.l #$10,d2
		moveq.l #$01,d3
		jmp     sub_00067E(pc)
