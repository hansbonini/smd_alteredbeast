; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008F92: 008F92-0090C4 (confirmed: executed in the CDL runs)

sub_008F92:
		bset.b  #$07,$0002(a0)
		beq.w   loc_009028
		jsr     sub_00419A(pc)
		jsr     sub_0090C4(pc)
		tst.b   $0001(a0)
		beq.s   loc_008FD2
		subq.b  #$01,$0031(a0)
		beq.s   loc_008FB2
		rts
loc_008FB2:
		btst.b  #$01,($B104).w
		bne.s   loc_008FC0
		move.b  #$01,($D000).w
loc_008FC0:
		btst.b  #$02,($B104).w
		bne.s   loc_008FCE
		move.b  #$01,($D040).w
loc_008FCE:
		bra.w   sub_004120
loc_008FD2:
		bset.b  #$01,$0030(a0)
		bne.s   loc_008FE0
		move.b  #$80,$0031(a0)
loc_008FE0:
		subq.b  #$01,$0031(a0)
		bne.s   loc_009026
		move.b  #$01,$0001(a0)
		move.b  #$68,$0031(a0)
		jsr     sub_004CBA(pc)
		move.b  #$2D,$0000(a6)
		move.w  #$00C0,$0018(a6)
		move.w  #$00C0,$0014(a6)
		btst.b  #$02,($B104).w
		bne.s   loc_009026
		jsr     sub_004CBA(pc)
		move.b  #$2D,$0000(a6)
		move.w  #$0168,$0018(a6)
		move.w  #$00C0,$0014(a6)
loc_009026:
		rts
loc_009028:
		jsr     (sub_004A9A).l
		bsr.w   sub_004CBA
		move.b  #$11,$0000(a6)
		move.w  #$00C0,$0018(a6)
		move.w  #$0180,$0014(a6)
		move.w  #$0298,$002A(a6)
		beq.s   loc_009070
		btst.b  #$02,($B104).w
		bne.s   loc_009070
		bsr.w   sub_004CBA
		move.b  #$11,$0000(a6)
		move.w  #$0170,$0018(a6)
		move.w  #$0180,$0014(a6)
		move.w  #$0298,$002A(a6)
loc_009070:
		move.w  #$0120,$0018(a0)
		move.w  #$0100,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_052ECE,$000a(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$01,$0012(a0)
		move.b  #$01,$0011(a0)
		move.b  #$00,$0033(a0)
		move.w  #$00A0,$0036(a0)
		move.w  #$00A0,$0038(a0)
		move.w  #$00D0,$0034(a0)
		move.b  #$20,$0032(a0)
		jmp     sub_00419A(pc)
