; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003F58: 003F58-003F76 (confirmed: executed in the CDL runs)

sub_003F58:
		lea     ($D02E).w,a1
		move.l  #$4E000003,d1
		movea.l ($D026).w,a3
		bsr.s   sub_003F76
		lea     ($D06E).w,a1
		move.l  #$54400003,d1
		movea.l ($D066).w,a3
