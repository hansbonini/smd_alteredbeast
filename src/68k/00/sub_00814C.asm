; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00814C: 00814C-008178 (confirmed: executed in the CDL runs)

sub_00814C:
		move.b  #$01,$0001(a0)
		move.w  #$0004,d2
		move.l  #$FFFF0000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_00816E
		move.l  #$00010000,d1
		move.w  #$0008,d2
loc_00816E:
		move.l  d1,$0020(a0)
		move.w  d2,$000E(a0)
		rts
