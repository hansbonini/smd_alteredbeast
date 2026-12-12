; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00483A: 00483A-00484E (confirmed: executed in the CDL runs)

sub_00483A:
		lea     ($B144).w,a0
		lea     ($00A10003).l,a1
		bsr.w   sub_00484E
		lea     ($00A10005).l,a1
