; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009F0A: 009F0A-009F26 (confirmed: executed in the CDL runs)

sub_009F0A:
		move.b  #$00,(a5)
		move.b  (a5),d6
		move.b  #$00,$0002(a5)
		and.b   $0002(a5),d6
		btst.l  #$05,d6
		beq.s   loc_009F22
		rts
loc_009F22:
		move.l  (a7)+,d0
		bra.s   loc_009F06
