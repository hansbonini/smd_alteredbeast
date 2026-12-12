; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007240: 007240-007280 (confirmed: executed in the CDL runs)

sub_007240:
		subq.b  #$01,$0031(a0)
		beq.s   loc_007248
		rts
loc_007248:
		move.w  #$0000,d1
		bsr.w   sub_0062DA
		move.l  #$FFFF4000,d2
		move.w  #$0004,d3
		btst.l  #$07,d0
		beq.s   loc_00726A
		move.l  #$0000C000,d2
		move.w  #$0008,d3
loc_00726A:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.b  #$40,$0030(a0)
		move.b  #$01,$0001(a0)
		rts
