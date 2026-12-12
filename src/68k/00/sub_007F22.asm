; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007F22: 007F22-007F66 (confirmed: executed in the CDL runs)

sub_007F22:
		move.l  #$00000000,$001C(a0)
		subq.b  #$01,$0030(a0)
		beq.s   loc_007F5C
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcc.s   loc_007F42
		rts
loc_007F42:
		move.l  #$00020000,$001C(a0)
		cmpi.b  #$01,$0030(a0)
		beq.s   loc_007F54
		rts
loc_007F54:
		move.b  #$02,$0030(a0)
		rts
loc_007F5C:
		move.b  #$00,$0031(a0)
		bra.w   sub_00814C
