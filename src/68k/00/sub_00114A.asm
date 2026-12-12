; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00114A: 00114A-00117A (traced: reached by the static sweep)

sub_00114A:
		bclr.b  #$00,($B615).w
		bsr.w   sub_00224C
loc_001154:
		beq.s   loc_001178
		cmpi.b  #$01,d0
		beq.s   loc_001178
		andi.b  #$FE,$0030(a0)
		cmpi.b  #$03,$0032(a0)
		bne.s   loc_001172
		move.b  #$05,$0001(a0)
		rts
loc_001172:
		move.b  #$01,$0001(a0)
loc_001178:
		rts
