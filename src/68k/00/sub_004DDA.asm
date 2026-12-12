; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004DDA: 004DDA-004E0E (confirmed: executed in the CDL runs)

sub_004DDA:
		bset.b  #$07,$0002(a0)
		beq.w   loc_004F8E
		move.b  ($B104).w,d0
		andi.b  #$06,d0
		cmpi.b  #$06,d0
		bne.s   loc_004DFC
		move.l  #$00000000,$0020(a0)
		rts
loc_004DFC:
		tst.b   $0035(a0)
		bne.s   sub_004E1E
		lea     (sub_004E0E).l,a1
		jmp     (loc_0062CE).l
