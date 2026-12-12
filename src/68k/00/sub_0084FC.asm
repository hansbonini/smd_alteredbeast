; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0084FC: 0084FC-008532 (confirmed: executed in the CDL runs)

sub_0084FC:
		jsr     (sub_00224C).l
		bne.w   loc_0085C4
		bsr.w   sub_00419A
		cmpi.b  #$04,$0010(a0)
		beq.s   loc_008514
		rts
loc_008514:
		move.b  #$01,$0001(a0)
		subq.w  #$0008,$000E(a0)
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		move.b  #$01,$0010(a0)
		rts
