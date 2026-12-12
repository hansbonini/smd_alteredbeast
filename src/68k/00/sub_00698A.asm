; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00698A: 00698A-0069DA (confirmed: executed in the CDL runs)

sub_00698A:
		move.w  #$0078,d3
		cmpi.w  #$0080,$0018(a0)
		bcs.s   loc_0069A4
		move.w  #$01C8,d3
		cmpi.w  #$01C0,$0018(a0)
		bcc.s   loc_0069A4
		rts
loc_0069A4:
		move.w  d3,$0018(a0)
		rts
loc_0069AA:
		move.b  #$00,$002B(a0)
		move.b  #$20,$0013(a0)
		move.w  #$FFF3,$002C(a0)
		move.l  #Anim_03F63E,d1
		move.b  #$01,d2
		move.b  #$02,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$60,$0030(a0)
		rts
