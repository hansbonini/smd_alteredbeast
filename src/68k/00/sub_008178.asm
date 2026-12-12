; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008178: 008178-008194 (confirmed: executed in the CDL runs)

sub_008178:
		tst.b   $002E(a0)
		bne.s   loc_008188
		bset.b  #$07,$0002(a0)
		beq.w   loc_0083D6
loc_008188:
		lea     (sub_008194).l,a1
		jmp     (loc_0062CE).l
