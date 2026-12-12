; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008840: 008840-00887C (confirmed: executed in the CDL runs)

sub_008840:
		addi.l  #$00004000,$001C(a0)
		cmpi.w  #$0120,$0014(a0)
		bcc.s   loc_008852
		rts
loc_008852:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_008864
		rts
loc_008864:
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		move.b  #$01,$0001(a0)
		rts
