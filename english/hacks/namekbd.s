@ The name and comment keyboard opens on the ABC (英数) layout (English
@ patch only).
@
@ NameKbd_Reset (ov01 0x02217BF4) calls NameKbd_SetLayout(kbd, 0), the
@ hiragana layout, every time the keyboard opens.  The layouts are 0 かな,
@ 1 カナ, 2 英数 and 3 記号, the four tabs (choosing a tab calls it with the
@ tab's number, NameKbd_OnA); SetLayout also picks the tab drawn as chosen.

	.include "patch.inc"

	PATCH_OV_WORD 1, 0x02217C40, 0xE3A01000, 0xE3A01002	@ mov r1, #0 -> #2
