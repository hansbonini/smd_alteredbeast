; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009B6E: 009B6E-009BF2 (confirmed: executed in the CDL runs)

sub_009B6E:
		bset.b  #$03,($B622).w
		bne.s   loc_009B82
		move.b  #$01,($B61F).w
		move.b  #$00,($B620).w
loc_009B82:
		btst.b  #$04,($B622).w
		bne.s   loc_009BF0
		subq.b  #$01,($B61F).w
		beq.s   loc_009B92
		rts
loc_009B92:
		move.b  #$08,($B61F).w
		moveq.l #$00,d0
		move.b  ($B621).w,d0
		subq.b  #$01,d0
		lsl.w   #$02,d0
		lea     (TextScripts).l,a1
		adda.l  d0,a1
		movea.l (a1),a2
		moveq.l #$00,d0
		move.b  ($B620).w,d0
		adda.l  d0,a2
		move.b  (a2),d6
		cmpi.b  #$FF,d6
		beq.s   loc_009BEA
		cmpi.b  #$FE,d6
		bne.s   loc_009BCA
		bset.b  #$05,($B622).w
		bra.s   loc_009BE4
loc_009BCA:
		cmpi.b  #$FD,d6
		beq.s   loc_009BE4
		bsr.w   sub_004CBA
		move.b  #$38,$0000(a6)
		move.b  d6,$0010(a6)
		move.b  ($B620).w,$0030(a6)
loc_009BE4:
		addq.b  #$01,($B620).w
		rts
loc_009BEA:
		bset.b  #$04,($B622).w
loc_009BF0:
		rts
