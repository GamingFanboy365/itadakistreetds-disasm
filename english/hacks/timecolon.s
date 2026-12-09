@ The colons of the play time (00:00:00) on the member card move 4 px left
@ (English patch only).
@
@ Each colon is a text sprite of the string ： (0xFF1A, ov01 0x0224197C),
@ drawn twice between the hours, minutes and seconds.  The text sprite is
@ right-aligned, and the English 10x10 font's colon (code 0x16C,
@ font/latin10.txt) is 1 px wide with a 3 px advance where the Japanese one
@ is 2 px wide in a 10 px cell, so the colon moved right and touched the
@ next number.  4 px left puts it back in the middle of the gap.
@ MemberCard_Draw draws the play time at x 0xB3 and 0xCB and, on its other
@ page, the colons at 0xAF and 0xCA; ParkWelcome_DrawOam draws the member
@ list's card the same way, still and while it slides in (x = 0xB3 / 0xCB
@ minus the slide).
	.include "patch.inc"
	PATCH_OV_WORD 1, 0x0221BED8, 0xE3A02AB3, 0xE3A02AAF	@ mov r2, #0xb3000 -> #0xaf000
	PATCH_OV_WORD 1, 0x0221BEF4, 0xE3A02ACB, 0xE3A02AC7	@ mov r2, #0xcb000 -> #0xc7000
	PATCH_OV_WORD 1, 0x0221C638, 0xE3A02AAF, 0xE3A02AAB	@ mov r2, #0xaf000 -> #0xab000
	PATCH_OV_WORD 1, 0x0221C654, 0xE3A02ACA, 0xE3A02AC6	@ mov r2, #0xca000 -> #0xc6000
	PATCH_OV_WORD 1, 0x02228E28, 0xE3A02AB3, 0xE3A02AAF	@ mov r2, #0xb3000 -> #0xaf000
	PATCH_OV_WORD 1, 0x02228E48, 0xE3A02ACB, 0xE3A02AC7	@ mov r2, #0xcb000 -> #0xc7000
	PATCH_OV_WORD 1, 0x02229618, 0xE26000B3, 0xE26000AF	@ rsb r0, r0, #0xb3 -> #0xaf
	PATCH_OV_WORD 1, 0x02229674, 0xE26000CB, 0xE26000C7	@ rsb r0, r0, #0xcb -> #0xc7
