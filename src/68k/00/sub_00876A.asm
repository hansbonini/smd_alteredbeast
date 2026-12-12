; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00876A: 00876A-0087CA (confirmed: executed in the CDL runs)

sub_00876A:
		jsr     (sub_00224C).l
		bne.w   loc_0088E0
		subq.b  #$01,$0034(a0)
		beq.s   loc_00877C
		rts
loc_00877C:
		movea.l $0030(a0),a1
		move.b  #$01,$002A(a1)
		bclr.b  #$01,$0002(a0)
		move.b  #$01,$0001(a0)
		subq.w  #$0008,$000E(a0)
		subq.b  #$01,$0035(a0)
		beq.s   loc_00879E
		rts
loc_00879E:
		move.b  #$02,$0035(a0)
		move.b  #$04,$0001(a0)
		move.l  #$00010000,d2
		btst.b  #$02,$000F(a0)
		bne.s   loc_0087BE
		move.l  #$FFFF0000,d2
loc_0087BE:
		move.l  d2,$0020(a0)
		move.b  #$30,$0034(a0)
		rts
