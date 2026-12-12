; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0069DA: 0069DA-006A1A (confirmed: executed in the CDL runs)

sub_0069DA:
		bset.b  #$07,$0002(a0)
		beq.w   loc_0069EA
		jmp     (loc_006716).l
loc_0069EA:
		move.b  #$00,$002B(a0)
		move.b  #$40,$0013(a0)
		move.w  #$FFF3,$002C(a0)
		move.l  #Anim_03F652,d1
		move.b  #$01,d2
		move.b  #$02,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$60,$0030(a0)
		rts
