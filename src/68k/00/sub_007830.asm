; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007830: 007830-007854 (confirmed: executed in the CDL runs)

sub_007830:
		bset.b  #$07,$0002(a0)
		beq.w   loc_007A1A
		lea     (sub_007854).l,a1
		tst.b   $002A(a0)
		beq.w   loc_0062CE
		lea     (sub_007860).l,a1
		jmp     (loc_0062CE).l
