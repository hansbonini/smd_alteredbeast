; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0071C6: 0071C6-0071EA (confirmed: executed in the CDL runs)

sub_0071C6:
		addi.l  #$00008000,$001C(a0)
		subq.b  #$01,$0031(a0)
		beq.s   loc_0071D6
		rts
loc_0071D6:
		bsr.w   sub_0062BC
		move.w  #$0000,d0
		move.b  $002A(a0),d1
		move.w  #$FFE0,d2
		bra.w   loc_006554
