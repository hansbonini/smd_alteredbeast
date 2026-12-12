; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001806: 001806-00188E (traced: reached by the static sweep)

sub_001806:
		bset.b  #$07,$0002(a0)
		beq.w   loc_001846
		tst.b   ($E340).w
		beq.w   sub_004120
		jsr     sub_00419A(pc)
		jsr     sub_00224C(pc)
		move.b  $0001(a0),d0
		beq.s   loc_001828
		rts
loc_001828:
		subq.b  #$01,$0030(a0)
		beq.s   loc_001830
		rts
loc_001830:
		move.b  #$01,$0001(a0)
		move.l  #$FFFD8000,$0020(a0)
		move.w  #$0004,$000E(a0)
		rts
loc_001846:
		move.w  ($E354).w,d0
		addi.w  #$FFE8,d0
		move.w  d0,$0014(a0)
		move.w  ($E358).w,d0
		addi.w  #$FFDC,d0
		move.w  d0,$0018(a0)
		move.b  #$05,$0012(a0)
		move.b  #$05,$0011(a0)
		move.b  #$0D,$0030(a0)
		move.b  #$04,$0024(a0)
		bset.b  #$00,$0002(a0)
		bset.b  #$01,$0002(a0)
		move.l  #Anim_03EFC8,$000a(a0)
		jmp     sub_00419A(pc)
