; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0057A2: 0057A2-0057B2 (confirmed: executed in the CDL runs)

sub_0057A2:
		subq.b  #$01,$0036(a0)
		beq.s   loc_0057AA
		rts
loc_0057AA:
		bsr.w   sub_0062BC
		bra.w   sub_004120
