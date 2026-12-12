; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003C7C: 003C7C-003C9A (confirmed: executed in the CDL runs)

sub_003C7C:
		bclr.b  #$03,$0038(a0)
		beq.s   loc_003C8A
		bclr.b  #$00,$0025(a0)
loc_003C8A:
		bclr.b  #$02,$0038(a0)
		beq.s   loc_003C98
		bset.b  #$00,$0025(a0)
loc_003C98:
		rts
