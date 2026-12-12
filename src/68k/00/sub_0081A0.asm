; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0081A0: 0081A0-0081CE (confirmed: executed in the CDL runs)

sub_0081A0:
		bset.b  #$07,$0002(a0)
		cmpi.w  #$0002,($FE14).w
		bne.s   loc_0081B4
		move.b  #$60,$0013(a0)
loc_0081B4:
		subq.b  #$01,$0030(a0)
		beq.w   sub_004120
		addi.l  #$00008000,$001C(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
