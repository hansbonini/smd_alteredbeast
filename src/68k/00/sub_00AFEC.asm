; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AFEC: 00AFEC-00B036 (confirmed: executed in the CDL runs)

sub_00AFEC:
		move.l  #$59600000,($00C00004).l
		lea     (Segard_04195C).l,a0
		jsr     sub_0046F4(pc)
		move.l  #$940593D0,d0
		move.l  #$96B995A0,d1
		move.w  #$977F,d2
		move.l  #$00804020,d3
		jsr     ($F200).w
		move.l  #$940393F0,d0
		move.l  #$96BF95C0,d1
		move.w  #$977F,d2
		move.l  #$00805C00,d3
		jsr     ($F200).w
loc_00B034:
		rts
