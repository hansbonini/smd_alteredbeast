; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003C50: 003C50-003C7C (confirmed: executed in the CDL runs)

sub_003C50:
		btst.b  #$03,($B190).w
		beq.s   loc_003C66
		bset.b  #$03,$0038(a0)
		bclr.b  #$02,$0038(a0)
		rts
loc_003C66:
		btst.b  #$02,($B190).w
		beq.s   loc_003C7A
		bset.b  #$02,$0038(a0)
		bclr.b  #$03,$0038(a0)
loc_003C7A:
		rts
