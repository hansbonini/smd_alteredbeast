; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AFBA: 00AFBA-00AFEC (confirmed: executed in the CDL runs)

sub_00AFBA:
		bclr.b  #$00,($B15E).w
		beq.s   loc_00AFCC
		move.b  #$02,($B15F).w
		bsr.w   sub_00B036
loc_00AFCC:
		bclr.b  #$02,($B15E).w
		beq.s   loc_00AFDE
		move.b  #$01,($B15F).w
		bsr.w   sub_00B058
loc_00AFDE:
		bclr.b  #$01,($B15E).w
		beq.s   loc_00B034
		move.b  #$03,($B15F).w
