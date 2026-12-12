; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B348: 00B348-00B374 (confirmed: executed in the CDL runs)

sub_00B348:
		move.l  #$5A800003,($00C00004).l
		lea     (Segard_07E370).l,a0
		bsr.w   sub_0046F4
		move.w  ($B174).w,d0
		asl.w   #$02,d0
		movea.l FireballArtTable(pc,d0.w),a0
		move.l  #$72800002,($00C00004).l
		jmp     sub_0046F4(pc)
