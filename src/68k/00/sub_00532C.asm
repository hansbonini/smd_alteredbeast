; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00532C: 00532C-0053B4 (confirmed: executed in the CDL runs)

sub_00532C:
		bsr.w   sub_004CBA
		bset.b  #$07,$0002(a6)
		move.b  #$10,$0000(a6)
		move.w  $0018(a0),$0018(a6)
		move.w  $0014(a0),$0014(a6)
		addi.w  #$FFC8,$0014(a6)
		move.w  #$0030,$000E(a6)
		move.l  #Anim_03F252,$000a(a6)
		move.l  #$FFFF8000,$001C(a6)
		move.l  #$FFFE0000,d2
		move.b  #$01,d3
		move.b  d1,d1
		beq.s   loc_00537C
		move.b  #$00,d3
		move.l  #$00020000,d2
loc_00537C:
		move.l  d2,$0020(a6)
		move.b  #$07,$0001(a6)
		move.b  d3,$0010(a6)
		move.b  #$03,$0030(a6)
		rts
loc_005392:
		move.b  #$00,$0001(a0)
		move.b  #$00,$002E(a0)
		move.b  d1,$002A(a0)
		move.w  #$0002,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
