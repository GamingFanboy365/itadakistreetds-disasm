# `.bin` files

`.bin` is not one format: the 46 `.bin` files in the ROM hold unrelated data.
This page lists each group with the code that reads it and what that code
proves about the layout.

## Pack containers

These have the [`.arc` pack layout](arc.md) and are unpacked by
`make assets`: `Avatar/avabody.bin`, `avahead.bin`, `avaface.bin`,
`avaitem.bin`, `avaother.bin`, `Effect/eff_data.bin`, `map/map_data.bin`,
`sys/ava_icon/ava_icon.bin` and `sys/msg_win.bin`. The readers of each are
listed in arc.md.

## `sys/chancecard.bin`

100 records of 0xEB8 bytes (376,800 bytes in all), one per chance card.
`ColleChanceCard_LoadCard(obj, n)` seeks to `n` × 0xEB8 and reads three parts:

| offset | size | use |
|---|---|---|
| 0 | 0x60 | `ColleChanceCard_LoadCardBg`: `GXS_LoadBGPltt` at 0x1A0 (sub BG colours 208–255) |
| 0x60 | 0xD80 | `ColleChanceCard_LoadCardBg`: `GXS_LoadBG1Char` at 0x7280 |
| 0xDE0 | 0xD8 | 9 rows of 12 u16 screen entries, each added to 0x394 − 0x14 × row and written into rows of the loaded `colle_other_bg_4.isc` screen |

0x7280 / 32 = 0x394: counted in 32-byte (16-colour) characters, the row-0
base is the index of the first character loaded from this record. In every
record, entry (row, column) names character 0x20 × row + column, so after the
addition the 9 × 12 cells walk through the record's 108 characters in order.
The palette nibble of the entries is 13–15, the slots the 0x60 bytes are
loaded into. `make assets` draws all 100 cards this way into
`verified/chancecard/`.

`files.narc` holds a different `sys/chancecard.bin`: one record that matches
none of the 100. It is drawn with the same layout into `unverified/chancecard/`.
No code opens `files.narc` (see docs/notes/unused_content_notes.md). On the board,
`Chance_LoadCardImage` (ov00) also reads the file into BG character memory.

## `msg/chara/msgBranch*.bin`

The talk-branch tables, described with [`.ena`](ena.md).

## `script/tutorial/rule00.bin`–`rule04.bin`

Board command scripts. `BoardCmdQueue_FormatScriptPath` builds
`/script/` + `tutorial/rule` + `%02d.bin` when its flag argument is 0, and
`BoardCmdQueue_LoadScriptFile` loads the file into a 0x1000-byte buffer that
`BoardCmdQueue_ReadCmd` steps through. `Board_UpdateState` starts them with
`BoardScript_Start(0, n)` on the tutorial board (mode 4 at board data +0x10A),
`n` being the park menu entry `ScenePark_Update` stored at board data +0x114.
With a non-zero flag the path is
`/script/NN.bin`, and no such file is in the ROM.

## `ai/VPParam.bin`

`PlayerCtl_LoadVPParam` reads a 12-byte header and one record with
`File_LoadRangeTo`. The u32 at +8 is the record size (0x350), and the file is
12 + 24 × 0x350 bytes. The u32 at +0 is 24, the number of records in the file; the use
of the u32 at +4 (0x35) is not known.

## `dwc/utility.bin`

Opened as `rom:/dwc/utility.bin` by `DWCi_ARClInit` in the Nintendo Wi-Fi
Connection settings utility (ov03). It is that library's resource file and is
not described here.

## `GeneralData/avatar_shop_*.bin`, `shop_lineup*_*.bin`

Read whole by `AvatarShop_LoadPartsData` (`avatar_shop_%s.bin`, head / body /
item / other) and `AvatarShop_LoadLineup` (`shop_lineup%d_%d.bin`) in ov01.
The wiki's
[Dress-Up Shop page](../../wiki/dress_up_shop.md) lists the contents.

`avatar_shop_*.bin` starts with three u16: the number of u32 in a row (3 for
head and body, 2 for item and other), 0, and the number of rows (52, 52, 41,
41). Rows start at 0x10. `AvatarShop_GetPrices` takes the buying price from
word 0 and the selling price from word 1; the use of word 2 is not known. Row 0
is the unknown item 「？」, and row 51 of head and body the mannequin.

`shop_lineup{123,4,5,6}_{1..4}.bin` holds one block for each of head, body,
item and other: u32 2, u32 n, two u32 0, then n pairs of u32 (row, chance in
percent). The first pair is (0, 0) and the last (−1, 100).
`AvatarShop_PickLineupItem` adds up the chances until they reach the day's
number from `AvatarShop_DateRandom`. The first number in the file name is the
shelf, the second one of four stock lists (`AvatarShop_GetTabNibble`).

## `script/demo/demoData00.bin`, `01.bin`, `script/message/messageData{Solo,Pair,Trio}.bin`

Each is 4 or 6 bytes (`ffffffff`, or a u32 followed by `ffff`). No path string
or code that reads them was found.
