; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0087FA: 0087FA-008840 (confirmed: executed in the CDL runs)

sub_0087FA:
		jsr     (sub_00224C).l
		bne.w   loc_0088EA
		addi.l  #$00004000,$001C(a0)
		btst.b  #$07,$001D(a0)
		beq.s   loc_008816
		rts
loc_008816:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_008828
		rts
loc_008828:
		andi.l  #$FFF00000,$0014(a0)
		move.l  #$00000000,$001C(a0)
		move.b  #$01,$0001(a0)
		rts
