; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007B50: 007B50-007BB0 (confirmed: executed in the CDL runs)

sub_007B50:
		addi.l  #$00004000,$001C(a0)
		cmpi.l  #$01320000,$0014(a0)
		bcc.s   loc_007B64
		rts
loc_007B64:
		move.l  #$01320000,$0014(a0)
		move.l  #$FFFD0000,$001C(a0)
		neg.l   $0020(a0)
		move.b  #$01,$0001(a0)
		move.w  #$0000,d1
		bsr.w   sub_0062DA
		bne.s   loc_007B8A
		rts
loc_007B8A:
		move.w  #$0004,d3
		move.l  #$FFFE0000,d2
		btst.l  #$07,d0
		beq.s   loc_007BA4
		move.w  #$0008,d3
		move.l  #$00020000,d2
loc_007BA4:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		bra.w   sub_00419A
