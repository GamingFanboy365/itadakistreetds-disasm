# Notes for a future "unused content" page

Working notes only: these are **candidates**, not confirmed unused content.
Items checked so far are written up in `docs/unused_content.md`: files.narc,
msgBranchData*.bin, the demo/message script files, the `/script/NN.bin` path,
the unused control codes, and the dice, two-kana and second 作 glyphs.
Each one needs checking (code references, other files, in-game testing) before
it goes into a proper `docs/unused_content.md`.

"Unused in text" below means: never appears in any of the 38 `.itms` message
files. The code or other data files may still use it.

## Font (ARM9 `0x020C4180`, codes 0x80–0x366)

* **Name ligature glyphs 0x271–0x278.** Two kana squeezed into one 10 px cell
  (they look like りゅ, ゅう, ん/, じゃ, イー, ーシ, ャイ, ザ). None appear in
  the message text. They may have been used for long character names in a
  fixed-width field. Check the name-display code.
* **Dice faces 0x35B–0x360** (1–6 pips). Not used in message text, and no
  UTF-16 input reaches them as dice (the converter maps Greek letters there,
  see below). Still to check: whether the dice UI draws them from the font.
* **Roman numeral Ⅰ at 0x320** is unused in text, while Ⅱ–Ⅷ are used
  (Dragon Quest game titles). DQ I may be written differently, or just not mentioned.
* **Blank cells 0x16E** (used 83 times before "saving" messages, probably a
  runtime icon) and **0x189–0x18E** (used for tarot kanji, so filled in at
  runtime). Not unused, but worth explaining on the page.
* About 90 other codes are never used in text (full list: run the glyph usage
  scan in the session log / rewrite it as a tool), including several kanji,
  lower-case letters and symbols. Lower-case letters may only be used for
  player names.
* Duplicate glyphs, rechecked against the 12px glyphs and `Font_Utf16ToGlyph`
  (see docs/formats/font.md): 0x26E is 績 (not 続) and 0x363 is 電 (not 竜),
  so those were misreadings. 作 0x263 is a real second 作 (0x1C3 is the
  one UTF-16 maps to; 0x263 is used after 製). ザ 0x278 and W 0x315 are part
  of the ligature / "Wi-Fi" glyph runs.
* `Font_Utf16ToGlyph` maps 薔薇躊躇麒麟檸檬 onto the ligature glyphs
  0x271-0x278, 歪腐曖縁故繋 onto the "Wi-Fi コネクション" glyphs
  0x315-0x31A, α β γ ω σ δ onto the dice faces 0x35B-0x360 and 凹凸 onto
  ▼ and …. Its table and the font disagree in exactly those slots, so the
  table may have been made for a different glyph set. Fact, not yet a
  conclusion.

## Message control codes

* Done (docs/unused_content.md). Counting now skips the parameter word after
  0x3A-0x3D, which changed the totals: 0x02-0x0A have no uses at all.

## Messages

* Many empty slots in the character-talk files (`AITalk*.itms` have 1245
  slots each, `OjamaTalk*.itms` 43). Check for slots that have text but are
  never selected by `msgBranchData.bin` / `msgBranchOfsData.bin`.

## Code / files

* Overlay 19 (0x420 bytes): **resolved, used.** It is board-map data (header
  id 0x7F, no name, districts `Area01`-`Area06` with no squares), see
  docs/formats/board.md. `MapPreview_BuildOverlay1B` shows it instead of the
  real map's preview on the map-select screen (`MapSelect_MoveCursor`,
  `SceneMapSelect_Update`, `SceneMapSelect_LoadSubGfx`) for entries whose flag in
  0x02247130 is set (`MapSelect_SetMapFlags` sets all 14, then clears those
  picked by a mask); `MapSelect_PrintMapValue` prints a fixed string for the
  same entries.
* `files.narc` (file id 28): **checked.** No code names it. The string
  `narc` appears nowhere in arm9 or the overlays, and the only callers of the
  id-based FS functions (`FS_OpenFileFast`, `FS_LoadArchive`, `FS_FindArchive`)
  are SDK internals (overlays, sound archive, ROM setup, Download Play,
  `DWCi_ARClInit`). 182 of its 184 entries are byte-identical to the loose
  files. The two that differ:
  * `Effect/eff_data.bin`: 164 pack entries against 167 in the loose file;
    the loose file has 3 more Nitro files at the end (BMD0, BMA0, BCA0), and
    entries from index 7 on differ in places.
  * `sys/chancecard.bin`: a single 0xEB8-byte card that matches none of the
    loose file's 100 cards in palette, characters or screen. `make assets`
    draws it (`unverified/chancecard/files_narc_card_000.png`).
  `ModelAnim_LoadEffEntryTo` accepts entry indices below 0xA7 (167), the
  loose file's count. Still to check: whether any call loads entries 164-166.
* Overlay 3 references `msg/*.bmg.l` (8 languages) and `NFTR` fonts. This is
  Nintendo Wi-Fi Connection library data, so probably not game content, but note it.
