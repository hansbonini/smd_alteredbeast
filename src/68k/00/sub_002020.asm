; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002020: 002020-0020D0 (traced: reached by the static sweep)

sub_002020:
		btst.b  #$01,$0030(a0)
		beq.s   loc_00202A
		rts
loc_00202A:
		bset.b  #$01,$0030(a0)
		move.w  #$0040,d1
		bsr.w   sub_00637C
		bne.s   loc_002056
		move.w  #$0070,d1
		bsr.w   sub_00637C
		bne.s   loc_002078
		move.w  #$0000,d1
		bsr.w   sub_00637C
		bne.s   loc_002080
		move.b  #$00,$0001(a0)
		rts
loc_002056:
		addq.b  #$01,$003F(a0)
		andi.b  #$03,$003F(a0)
		cmpi.b  #$03,$003F(a0)
		beq.s   loc_002070
		move.b  #$01,$0001(a0)
		rts
loc_002070:
		move.b  #$02,$0001(a0)
		rts
loc_002078:
		move.b  #$03,$0001(a0)
		rts
loc_002080:
		move.b  #$04,$0001(a0)
		bset.b  #$04,$003A(a0)
		btst.l  #$07,d0
		beq.s   loc_002098
		bclr.b  #$04,$003A(a0)
loc_002098:
		rts
loc_00209A:
		move.w  #$0160,$0018(a0)
		move.w  #$0134,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_0385E6,$000a(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$00,$0001(a0)
		move.b  #$6C,$0025(a0)
		move.b  #$02,$0024(a0)
		jmp     sub_00419A(pc)
