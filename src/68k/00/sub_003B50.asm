; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003B50: 003B50-003BB6 (confirmed: executed in the CDL runs)

sub_003B50:
		move.l  $001C(a0),d7
		addi.l  #$00003000,d7
		move.l  d7,$001C(a0)
		bmi.w   loc_003BB4
		cmpi.w  #$0008,$001C(a0)
		bcs.s   loc_003B72
		move.l  #$00013880,$001C(a0)
loc_003B72:
		movem.w d0-d3,-(a7)
		movem.l d7,-(a7)
		jsr     sub_003BFE(pc)
		movem.l (a7)+,d7
		movem.w (a7)+,d0-d3
		bcs.w   loc_003BAA
		swap    d7
		add.w   d7,d1
		jsr     sub_00067E(pc)
		bcc.w   loc_003BB4
		move.w  $0014(a0),d2
		add.w   d1,d2
		andi.w  #$000F,d2
		sub.w   d2,d7
		bmi.s   loc_003BB4
		swap    d7
		add.l   d7,$0014(a0)
loc_003BAA:
		clr.l   $001C(a0)
		bclr.b  #$07,$0025(a0)
loc_003BB4:
		rts
