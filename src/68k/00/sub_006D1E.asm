; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006D1E: 006D1E-006D56 (confirmed: executed in the CDL runs)

sub_006D1E:
		move.l  #$00020000,d2
		move.w  #$0014,d3
		btst.b  #$02,$000F(a0)
		bne.s   loc_006D3A
		move.l  #$FFFE0000,d2
		move.w  #$0018,d3
loc_006D3A:
		move.w  d3,$000E(a0)
		move.l  d2,$0020(a0)
		move.b  #$00,$0010(a0)
		move.b  #$00,$0011(a0)
		move.b  #$00,$0012(a0)
		rts
