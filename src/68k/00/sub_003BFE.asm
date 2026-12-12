; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003BFE: 003BFE-003C50 (confirmed: executed in the CDL runs)

sub_003BFE:
		move.b  $0004(a0),d7
		move.w  d7,-(a7)
		move.b  #$a6,$0004(a0)
		jsr     sub_00642E(pc)
		move.w  (a7)+,d7
		move.b  d7,$0004(a0)
		subq.b  #$01,d0
		bmi.s   loc_003C4A
		beq.s   loc_003C4E
		move.w  $0014(a1),d0
		cmpi.b  #$1D,(a1)
		bne.s   loc_003C38
		cmpi.w  #$0004,$000E(a1)
		bls.s   loc_003C32
		subi.w  #$0020,d0
		bra.s   loc_003C3C
loc_003C32:
		subi.w  #$0030,d0
		bra.s   loc_003C3C
loc_003C38:
		subi.w  #$0040,d0
loc_003C3C:
		move.w  d0,$0014(a0)
		ori.b   #$01,ccr
		andi.b  #$01,ccr
		rts
loc_003C4A:
		andi.b  #$FE,ccr
loc_003C4E:
		rts
