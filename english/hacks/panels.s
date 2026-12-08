@ The district name on the shop panels (English patch only).
@
@ The shop panel (MisePanel) and the auction's copy of it (Auction_DrawShopBox)
@ give the district name at the top a 70-pixel text sprite (centred, flags
@ 0x41) from x 2 of the 96-pixel panel, and put the label "エリア" ("district",
@ /sys/bg/mise_area_moji.isc, and the same tiles in kyoubai_miniinfo3.isc,
@ 4 x 2 tiles) to its right, from x 64.  The English name stands alone: the
@ label is not drawn, and the name gets 90 pixels (x 2 to 92), so it is
@ centred in the panel's header.
@
@   ov00 0x02203184  MisePanel_BuildSprites   mov r3, #0x46      <- mov r3, #0x5a
@   ov00 0x02202B18  MisePanel_Draw           bl BgMap_CopyRect  <- nop
@   ov00 0x021EE2F8  Auction_CreateShopTexts  mov r3, #0x46      <- mov r3, #0x5a
@   ov00 0x021EE3D0  Auction_DrawShopBox      bl BgMap_CopyRect  <- nop

	.include "patch.inc"

	PATCH_OV_WORD 0, 0x02203184, 0xE3A03046, 0xE3A0305A
	PATCH_OV_WORD 0, 0x02202B18, 0xEBF90C0B, 0xE1A00000
	PATCH_OV_WORD 0, 0x021EE2F8, 0xE3A03046, 0xE3A0305A
	PATCH_OV_WORD 0, 0x021EE3D0, 0xEBF95DDD, 0xE1A00000
