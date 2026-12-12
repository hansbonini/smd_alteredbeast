; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C1C6: 00C1C6-00C1EC (confirmed: executed in the CDL runs)

sub_00C1C6:
		lea     ($FE08).w,a1
		moveq.l #$00,d2
		lea     Text_00C232(pc),a6
		move.w  ($B192).w,d0
		bsr.s   sub_00C1EC
		lea     Text_00C23E(pc),a6
		bsr.s   sub_00C1EC
		lea     Text_00C24A(pc),a6
		bsr.s   sub_00C1EC
		lea     Text_00C256(pc),a6
		bsr.s   sub_00C1EC
		lea     Text_00C262(pc),a6
