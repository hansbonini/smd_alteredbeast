; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0030C6: 0030C6-00315C (confirmed: executed in the CDL runs)

sub_0030C6:
		andi.w  #$81BC,$0002(a0)
loc_0030CC:
		jsr     sub_003C7C(pc)
		bclr.b  #$06,$0025(a0)
		bclr.b  #$05,$0025(a0)
		bclr.b  #$01,$0002(a0)
		move.b  #$01,$0024(a0)
		cmpi.w  #$0006,$002A(a0)
		beq.s   loc_003108
		andi.b  #$81,$0002(a0)
		jsr     sub_003BB6(pc)
		bcc.w   loc_003314
		btst.b  #$01,($B190).w
		bne.w   loc_0032E4
loc_003108:
		cmpi.w  #$00A8,$0018(a0)
		bhi.s   loc_00312C
		bset.b  #$01,$0025(a0)
		jsr     sub_003BFE(pc)
		bne.s   loc_00312C
		or.w    d5,d5
		beq.s   loc_00312C
		bset.b  #$02,$0025(a0)
		bne.s   loc_00312C
		jmp     sub_003240(pc)
loc_00312C:
		bclr.b  #$02,$0025(a0)
		cmpi.w  #$00B8,$0018(a0)
		bhi.s   loc_00314C
		btst.b  #$01,$0025(a0)
		beq.s   loc_00314C
		bclr.b  #$00,$0025(a0)
		bra.w   loc_0031EE
loc_00314C:
		bclr.b  #$01,$0025(a0)
		move.b  #$01,$0012(a0)
		clr.b   $0010(a0)
