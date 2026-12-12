; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007ADC: 007ADC-007B50 (confirmed: executed in the CDL runs)

sub_007ADC:
		jsr     (sub_00224C).l
		bne.w   loc_007C52
		addi.l  #$00004000,$001C(a0)
		cmpi.l  #$01320000,$0014(a0)
		bcc.s   loc_007AFA
		rts
loc_007AFA:
		move.l  #$01320000,$0014(a0)
		move.l  #$FFFE0000,$001C(a0)
		neg.l   $0020(a0)
		move.b  #$02,$0001(a0)
		move.w  #$0040,d1
		bsr.w   sub_0062DA
		bne.s   loc_007B20
		rts
loc_007B20:
		move.b  #$08,$0034(a0)
		move.l  $0020(a0),$0030(a0)
		addq.w  #$0008,$000E(a0)
		move.l  #$00000000,$0020(a0)
		move.l  #$00000000,$001C(a0)
		move.b  #$03,$0001(a0)
		bset.b  #$01,$0002(a0)
		bra.w   sub_00419A
