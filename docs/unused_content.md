# Unused content

Content in the ROM that the game never shows, and code paths that never run.
Each entry says how it was checked. "No reader found" means a search of all
code (arm9, arm7 and every overlay) for the path, file id or address came up
empty. Unchecked candidates stay in `docs/notes/unused_content_notes.md`
until they are verified.

## Files

### `files.narc`

A NARC archive (file id 28) of 184 files. No game code opens it:

- The string `narc` appears nowhere in arm9 or the overlays.
- The game opens its files by path. The only callers of the id-based file
  functions (`FS_OpenFileFast`, `FS_LoadArchive`, `FS_FindArchive`) are SDK
  internals: overlays, the sound archive, ROM setup, Download Play and the
  Wi-Fi settings utility.

182 of its entries are byte-identical to the loose files of the same name.
The other two differ:

| entry | in `files.narc` | loose file |
|---|---|---|
| `Effect/eff_data.bin` | 164 pack entries | 167 entries; the extra 3 at the end are a model, a material animation and a skeletal animation (`BMD0`, `BMA0`, `BCA0`), and some earlier entries differ |
| `sys/chancecard.bin` | 1 card | 100 cards |

The one chance card in `files.narc` matches none of the 100 shipped cards in
palette, characters or screen. `make assets` draws it with the shipped
cards' layout to `unverified/chancecard/files_narc_card_000.png`.
`ModelAnim_LoadEffEntryTo` accepts entry numbers up to 0xA6 (166), which fits
the loose `eff_data.bin`.

### `msg/chara/msgBranchData.bin`, `msgBranchDataOja.bin`

Per-branch slot counts for the character talk (layout in
[formats/ena.md](formats/ena.md)). They are entries 50 and 52 of the talk
file table `gTalkMsgFilePaths`, but no code opens them. The counts they hold
can also be worked out from `msgBranchOfsData*.bin`, which the code does read.

### `script/demo/demoData00.bin`, `demoData01.bin`, `script/message/messageData{Solo,Pair,Trio}.bin`

4–6 bytes each. No path string and no reader found
([formats/bin.md](formats/bin.md)).

## Code paths

### Board scripts outside `tutorial/`

`BoardCmdQueue_FormatScriptPath` builds `/script/tutorial/ruleNN.bin` when
its flag argument is 0 and `/script/NN.bin` otherwise. No `/script/NN.bin`
exists in the ROM. The only caller chain (`Board_UpdateState` →
`BoardScript_Start` → `BoardCmdQueue_LoadScript`) passes the constant 0, so the
other path is never built.

### Message control codes that no message uses

The handler table `gMsgControlCodeHandlers` covers codes 0x00–0x50. Counted
over all 38 `.itms` files (see [formats/itms.md](formats/itms.md)), these have
a handler but no use:

| code | handler |
|---|---|
| 0x02–0x0A | `MsgCC_Nop` (0x4B shares it and is used once) |
| 0x0B | inserts the string at `0x021BBC94`, the same as 0x39, which is used |
| 0x0E | inserts the constant UTF-16 string `ＨＯＮＯ` (`0x020BD818`) |
| 0x2A | inserts the next argument as a number |
| 0x3E | no-op; unlike 0x3A–0x3D it takes no parameter |

## Font glyphs

The message font is at arm9 `0x020C4180` (10×10) and `0x020C8A10` (12-pixel).
Codes are listed in `config/charmap.txt`.

- **Dice faces 0x35B–0x360** (one to six pips). No message uses them.
  A search of all code and data for these codes as 16-bit values next to
  other glyph codes found only unrelated numbers. The dice value in text is printed in
  digits (`MsgCC11_InsertDiceValue` → `Msg_AppendDecimal`). The UTF-16
  converter `Font_Utf16ToGlyph` maps α β γ ω σ δ to these slots, not dice.
- **Second 作 at 0x263.** No message uses it (作 0x1C3 is used 36 times),
  `Font_Utf16ToGlyph` never produces it, and the search found no reference
  to it.

## Checked: used after all

- **Overlay 19** (data only) is a board map that the map-select screen
  shows as the preview for some entries ([formats/board.md](formats/board.md)).
- **Glyphs 0x189–0x18E** are blank in the 10×10 font but drawn in the
  12-pixel font, and messages use each of them 1–3 times.
- **Glyphs 0x271–0x278** are in no message, but four character names use
  them. The name strings in the character table (`0x020B47E4`, read through
  `Chara_GetInfo`) write 薔薇, 躊躇, 麒麟 and 檸檬 where the glyphs should go,
  and `Font_Utf16ToGlyph` maps those code points to 0x271–0x278. The
  entries' kana readings show what each pair stands for: 薔薇おう is
  りゅうおう, もも躊躇 is ももんじゃ, ワル麒麟 is ワルイージ and 檸檬リン is
  キャサリン. Each pair squeezes three small kana into two cells, so these
  names fit in four.
