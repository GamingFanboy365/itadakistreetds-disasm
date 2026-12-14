@ Room for the English words a message inserts (English patch only).
@
@ Msg_LoadString and Msg_LoadTalkString expand a message's control codes
@ (Msg_ExpandControlCodes) into a heap buffer whose size Msg_CalcExpandedLength
@ works out first: one character for each plain character and, for each
@ control code, the number in the table at 0x020B7F80 (one word per code).
@ For the codes that insert a string that number is the longest Japanese
@ word: 7 for a district, a square or a building, 12 for the board, 10 for
@ a dress-up item, 3 for a spell.  Msg_AppendUtf16String copies the word
@ with no limit, so a longer English word ("Port Prospect", "General
@ Store", "Castle Trodain") ran past the buffer into the next heap block's
@ header.  An emulator went on; a DS read a pointer made of letters from
@ unmapped memory and crashed, at random as far as a player could tell.
@ Every code that inserts a string now counts 48 characters, more than any
@ English word (the longest is 25); the plain characters count as before.
	.include "patch.inc"
	PATCH_WORD 0x020B7FAC, 7, 48	@ {0B} MsgCC0B_InsertGlobalString
	PATCH_WORD 0x020B7FB0, 7, 48	@ {0C} MsgCC0C_InsertPlayerName
	PATCH_WORD 0x020B7FB4, 7, 48	@ {0D} MsgCC0D_InsertCurrentPlayerName
	PATCH_WORD 0x020B7FB8, 3, 48	@ {0E} MsgCC0E_InsertConstString
	PATCH_WORD 0x020B7FBC, 7, 48	@ {0F} MsgCC0F_InsertDistrictName
	PATCH_WORD 0x020B7FC0, 7, 48	@ {10} MsgCC10_InsertSquareName
	PATCH_WORD 0x020B8010, 7, 48	@ {24} MsgCC24_InsertTableString (shop grade)
	PATCH_WORD 0x020B8034, 7, 48	@ {2D} MsgCC2D_InsertSquareKindName (building)
	PATCH_WORD 0x020B8038, 3, 48	@ {2E} MsgCC2E_InsertFixedString
	PATCH_WORD 0x020B8054, 6, 48	@ {35} MsgCC35_InsertFixedString
	PATCH_WORD 0x020B8058, 12, 48	@ {36} MsgCC36_InsertMapName
	PATCH_WORD 0x020B8064, 4, 48	@ {39} MsgCC39_InsertString021BBC94
	PATCH_WORD 0x020B8084, 7, 48	@ {41} MsgCC41_InsertTableString (monster)
	PATCH_WORD 0x020B808C, 3, 48	@ {43} MsgCC43_InsertTableString (spell)
	PATCH_WORD 0x020B8090, 4, 48	@ {44} MsgCC44_InsertMode14CharaName
	PATCH_WORD 0x020B8094, 10, 48	@ {45} MsgCC45_InsertTableString (dress-up item)
	PATCH_WORD 0x020B809C, 4, 48	@ {47} MsgCC47_InsertArgString
