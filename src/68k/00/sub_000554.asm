; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000554: 000554-00057E (confirmed: executed in the CDL runs)

sub_000554:
		bset.b  #$07,$0002(a0)
		beq.s   loc_000548
		bclr.b  #$05,-$007D(a0)
		tst.b   $0010(a0)
		beq.w   sub_004120
		cmpi.w  #$0002,($FE14).w
		bne.s   loc_000578
		bset.b  #$05,-$007D(a0)
loc_000578:
		moveq.l #$34,d0
		jmp     sub_00023E(pc)
