; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0058F2: 0058F2-005916 (confirmed: executed in the CDL runs)

sub_0058F2:
		subq.b  #$01,$0036(a0)
		beq.s   loc_0058FA
		rts
loc_0058FA:
		move.b  #$03,$0001(a0)
		subi.w  #$0010,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
