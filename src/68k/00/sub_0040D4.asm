; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0040D4: 0040D4-0040EC (confirmed: executed in the CDL runs)

sub_0040D4:
		move.l  $001C(a0),d0
		add.l   $0014(a0),d0
		cmpi.l  #$01C00000,d0
		bhi.w   sub_004120
		move.l  d0,$0014(a0)
		rts
