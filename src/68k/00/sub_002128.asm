; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002128: 002128-002152 (traced: reached by the static sweep)

sub_002128:
		btst.b  #$07,$0021(a0)
		bne.s   loc_00213A
		cmpi.w  #$01E0,$0018(a0)
		bcc.s   loc_002144
		rts
loc_00213A:
		cmpi.w  #$0060,$0018(a0)
		bcs.s   loc_002144
		rts
loc_002144:
		neg.l   $0020(a0)
		bchg.b  #$02,$000F(a0)
		jmp     sub_00419A(pc)
