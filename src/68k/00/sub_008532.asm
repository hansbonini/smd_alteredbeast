; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008532: 008532-00856A (confirmed: executed in the CDL runs)

sub_008532:
		bsr.w   sub_00642E
		beq.s   loc_00853E
		cmpi.b  #$02,d0
		beq.s   loc_008550
loc_00853E:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_008550
		rts
loc_008550:
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		move.b  #$01,$0001(a0)
		bra.w   loc_008654
