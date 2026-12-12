; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004C02: 004C02-004C2C (confirmed: executed in the CDL runs)

sub_004C02:
		andi.w  #$000F,d4
		bne.s   loc_004C14
		tst.w   d5
		bne.s   loc_004C20
		addi.l  #$00020000,d7
		bra.s   loc_004C2A
loc_004C14:
		bset.l  #$00,d5
		bne.s   loc_004C20
		move.l  d7,($00C00004).l
loc_004C20:
		add.w   ($B108).w,d4
		move.w  d4,($00C00000).l
loc_004C2A:
		rts
