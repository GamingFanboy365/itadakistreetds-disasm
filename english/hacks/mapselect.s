@ The board names on the map select screen (English patch only).
@
@ Each board's name is two 70-pixel text sprites (english/text/strings/ov01.txt).
@ MapSelect_DrawMain draws both, one above the other, when the board's word in
@ the table at ov01 0x022352E0 (indexed by the cursor) is nonzero; otherwise it
@ draws only the first, one line lower.  The Japanese has one line for five
@ names that are two lines in English:
@
@   ov01 0x022352E0  Castle / Trodain        0 <- 1
@   ov01 0x022352EC  Mt. / Magmageddon       0 <- 1
@   ov01 0x022352F4  Robbin' Hood / Ruins    0 <- 1
@   ov01 0x02235304  Peach's / Castle        0 <- 1
@   ov01 0x02235314  Bowser's / Castle       0 <- 1

	.include "patch.inc"

	PATCH_OV_WORD 1, 0x022352E0, 0, 1
	PATCH_OV_WORD 1, 0x022352EC, 0, 1
	PATCH_OV_WORD 1, 0x022352F4, 0, 1
	PATCH_OV_WORD 1, 0x02235304, 0, 1
	PATCH_OV_WORD 1, 0x02235314, 0, 1
