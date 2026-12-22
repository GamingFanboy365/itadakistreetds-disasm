# How the English patch is made

A running record of the work on the English patch: what was done, why, how
it was checked, and what is still open. Newest entries are at the bottom.
Everything here can be checked against the files in this repository; the
disassembly (`asm/`, `docs/`) is the evidence for every statement about how
the game works.

How the work is done, in general:

* The Japanese ROM is never changed by the patch sources. `make` must still
  rebuild it byte for byte; `make english` builds the English ROM from a copy.
* Every change to the game's code is a source file in `english/hacks/` with
  the original instructions it replaces written next to it, and the tool that
  applies it checks those original bytes first.
* Official English names and terms come from the Fortune Street localization
  (the North American release of the series' Wii game) wherever that game has
  the same thing. They are listed in [`text/terms.md`](text/terms.md).
* Changes are tested in an emulator where a screen can be reached. Where one
  was not reached, the entry says so. Nothing has been tested on hardware yet.
* The translation is done by Claude (an AI model by Anthropic), working from
  the Japanese text in the ROM. Corrections are welcome.

## Pipeline

* Patch built on top of the Japanese ROM: translated message files are
  rebuilt with `tools/msgtool.py` (it re-points every message, so a
  translation may be longer than the Japanese), then the ROM is repacked and
  a BPS patch is made (`english/tools/build.py`, `mkpatch.py`).
* A message file that grows is moved past the end of the ROM. Tested in an
  emulator: a lengthened `ThemeParkSysMsg` loaded and showed its new text.
* Graphics with Japanese drawn in are catalogued in
  [`graphics/catalogue.md`](graphics/catalogue.md). Edited PNGs are imported by
  `make english`. Tested in an emulator with an edited map and an edited
  sprite sheet (test edits only, no English graphics yet).

## Latin font for message windows

* Found in the code: message windows already draw the 12-pixel font
  proportionally, each glyph as wide as its byte in `gFontGlyphWidths`
  (`docs/formats/font.md`). The font's Latin letters were all 8 px wide.
* Drawn for this project: A–Z, a–z, 0–9, a half-width space and 16 punctuation
  marks in [`font/latin12.txt`](font/latin12.txt), in the game's letter/shadow
  colours, with proportional widths. They replace the existing Latin glyphs
  (same character codes), so no code change was needed.
* `font/charmap_en.txt` lets the text be written in ASCII.
* Checked: a window adds one blank column before each glyph, so each glyph is
  its letter plus one shadow column. Tested in an emulator in the
  `ThemeParkSysMsg` #173 window: two English lines with every punctuation mark
  drew as previewed.

## Window widths

* Found in the code: `TextBox_DrawText` does not wrap. When a line reaches the
  window's edge, the rest of the line is skipped. Seen in the emulator: a
  237 px line lost its last word in a window that showed 206 px.
* So `english/tools/textcheck.py` measures every translated line with the
  English fonts against a width per message in
  [`text/limits.cfg`](text/limits.cfg), and checks that no control code was
  lost. `make english` runs it first and stops on a problem. Names and numbers
  inserted at run time count as a fixed, generous width.

## GameSysMsg (board system messages)

* All 166 messages translated, using the Fortune Street terms.
* Seen in an emulator: #56 in the stock screen's fixed box, #116 in the help
  box of the options screen, #138 in the bank's square-description panel.
  The buy/invest/auction prompts were not reached in the emulator and are
  checked by width only. Their windows are sized to the text (seen with the
  Japanese prompts), so lines may use most of the screen.
* Corrections: #116 "Canceling and returning to the game." became "Cancel and
  return to the game." — it describes what the Cancel button does. #95 the same.
* Not yet translated: words the game inserts that are not in message files.
  The vacant-plot buildings, shop grades, Monster Colosseum monsters, spells
  and avatar parts are UTF-16 strings in ARM9 (listed in `english/README.md`).
  District, shop and board names are in the board data. The square names
  above the descriptions (e.g. ぎんこう) are still Japanese.

## Variable widths for the 10×10 sprite font

* Found in the emulator: the board's square descriptions (`GameSysMsg`
  #138–160) are not drawn in a message window but into a sprite, with the
  10×10 font. Found in the code: `TextCanvas_PutGlyph` advances the pen a
  fixed 10 px (9 px in one mode) after every glyph, so English there was
  limited to 9 letters a line, each in a 10 px cell.
* Drawn for this project: [`font/latin10.txt`](font/latin10.txt), the same 78
  characters for the 10×10 font, smaller (6 px capitals, descenders below),
  with the shadow and outline colours the font's own glyphs use.
* Code change [`hacks/vwf10.s`](hacks/vwf10.s): one instruction of
  `TextCanvas_PutGlyph` becomes a branch to a ten-instruction routine that
  looks up the advance of the Latin glyphs in a 105-byte table; every other
  glyph still advances 10 px. Routine and table are written over the font's
  glyph slots for codes 0x189–0x18E, which are blank in this font, so the
  ARM9 binary keeps its size. `english/tools/font10.py` checks that those
  bytes are blank and that the replaced instruction is the expected one.
* Checked in the code: `TextCanvas_BlitGlyph` only paints canvas pixels that
  are still blank, so letters placed closer than 10 px keep each other's
  pixels; neighbouring letters share an outline column.
* Tested in an emulator: the bank's description panel shows the English text
  with the new widths and fits the panel (84 px for text, measured there).
* Known limits: those six codes (術 星 月 皇 吊 審) can no longer be drawn with
  the 10×10 font (they were blank in it already).
* Later (see *Inserted words*): centring by 10 px a character did cause a
  problem, and is now fixed.

## Inserted words: square names, buildings, shop grades

* Found in the code: the names on the board's square panels, the vacant-plot
  buildings (`{2D}` in messages), the shop grades (`{24}`) and the building
  descriptions are not in message files. They are UTF-16 strings in the ARM9
  binary, reached through pointer tables (`SquareType_GetLabel` at
  `0x020346A0`, tables at `0x020B68F0`, `0x020B69B0`, `0x020B69D0`,
  `0x020BAD58` and `0x020BB178`).
* New tool `english/tools/strings.py` and files `english/text/strings/`: one
  line per string, the RAM address of the Japanese and the English. A
  translation that fits is written over the Japanese.
* Most English names are longer than the Japanese, and the ARM9 binary has no
  free space for them. Checked in the code: `do_autoload` (`0x020009FC`)
  copies every entry of the module's autoload list, however many there are,
  and the main arena starts at `0x02256FE0`, just after the largest overlay
  (`data_020089F0`, returned by `OS_GetInitArenaLo`). So the tool adds a
  third autoload entry: a block appended to the ARM9 binary, copied to
  `0x02256FE0` at boot. The arena start moves past it and every pointer to a
  moved string is changed. 108 strings moved (about 3 KB).
* The longer ARM9 binary covers the overlay table and overlay 0, which came
  right after it in the ROM. `tools/ndsbuild.py` now moves both to the end of
  the ROM. With unchanged input it still rebuilds the Japanese ROM byte for
  byte (checked). `english/tools/mkpatch.py` now copies moved data from the
  original ROM, so the patch stays small (31 KB).
* Found in the code: the game's UTF-16-to-glyph table maps ASCII letters,
  digits, space, + and - to their glyphs and every other ASCII character to
  '－'. The tool writes punctuation as the full-width characters it does map.
  The second line of a building panel goes through `swprintf` (a
  16-character buffer), so `%ld` stays ASCII and `%` elsewhere becomes the
  full-width ％.
* Later: the rule above also caught the `%02ld` of the suspend panel's date
  (ov00 `0x02225382`, `20%02ld/%ld/%ld`), which showed as "20%02ld/8/1".
  The tool now keeps any printf conversion (`%ld`, `%02ld`, `%ls`, ...)
  ASCII, and stops if a string's conversions differ from the Japanese
  string's, since `swprintf` reads its arguments by them. Checked in an
  emulator: the panel reads "Date Played 2008/1/1".
* Names follow Fortune Street where that game has the same square: Bank,
  Shop, Vacant Plot, Spade, Heart, Diamond, Club, Change-of-suit, Venture,
  Take-a-break, Boon (ラッキー), Boom (超ラッキー), Arcade, Stockbroker,
  Roll-on, Backstreet (旅の扉), Switch, Cannon, Magmalice; buildings
  Checkpoint, Circus, Balloonport, Estate Agency. Fortune Street has no
  shrine or bar (it has a Tax Office and a Home instead), so しんでん and さかば
  are Shrine and Bar. Translated as written: 土管 Warp Pipe, 火山噴火スイッチ
  Eruption Switch, 木の店 Wood Shop. The shop grades are Paper, Straw, Wood,
  Copper, Silver and Gold Shop, then Grand Cross.
* Found in the emulator: a shop's panel shows its grade centred above the
  picture, and "Straw Shop" lost its first letter. `TextSprite_SetString`
  centres a string by counting 10 px a character, but the English letters
  are narrower. The fix is code change
  [`hacks/vwf10_measure.s`](hacks/vwf10_measure.s): three instructions of
  `TextSprite_SetString` call a routine that adds up the same widths
  `vwf10.s` uses. Text with no Latin letters measures exactly as before. The
  routine sits at the start of the boot-loaded block, because the `vwf10.s`
  area is full.
* Tested in an emulator: the Bank, Arcade and Club panels show their English
  names; "Paper Shop" and "Straw Shop" are centred and whole. Not reached in
  the emulator: the vacant-plot build menu and the building panels (their
  lines are checked by `textcheck.py`: 84 px on the panel, 120 px in the
  menu, which is the width of the Japanese's longest line there).
* Not done yet: the casino monsters, spells and avatar parts.

## Message buffers and the board crash (hacks/msgbudget.s)

* Reported: random crashes while playing a board, on a DS through
  TWiLightMenu++ and on a DSPico. Not seen in an emulator. The player who
  reported them says the game runs without them since the fix.
* Found in the code: `Msg_LoadString` and `Msg_LoadTalkString` expand every
  message's control codes (`Msg_ExpandControlCodes`, `0x02050E88`) into a
  heap buffer sized by `Msg_CalcExpandedLength` (`0x02051948`): one
  character per plain character, and per control code the number in a table
  at `0x020B7F80`. For a code that inserts a word that number is the longest
  Japanese word: 7 for a district (`{0F}`), square or shop (`{10}`),
  building (`{2D}`), shop grade (`{24}`) or player name, 12 for the board
  (`{36}`), 10 for a dress-up item (`{45}`), 3 for a spell (`{43}`).
  `Msg_AppendUtf16String` copies the word without a limit. "General Store",
  "Estate Agency", "Port Prospect" or "Castle Trodain" ran past the buffer
  into the next block's header in the heap (`NNS_FndCreateExpHeapEx`, one heap
  for the whole arena).
* Why only on hardware: the header's pointers became letters (glyph codes
  such as `0x00C1`). The heap later followed them. On a DS the MPU leaves
  `0x00000000`–`0x00FFFFFF` unmapped, so the read aborts. DeSmuME maps the
  ITCM there and does not emulate the MPU, so it read on.
* Shown in an emulator: a 13-letter player name before "It's …'s turn."
  broke the heap (a block's size became `0x0392D61C`; the lists of free and
  used blocks no longer tiled the arena). The same run without the long name
  stayed whole.
* Fix: every code that inserts a word now counts 48 characters (the longest
  English word is 25, a dress-up item). That costs a few hundred bytes per
  message while it is shown. The same test now leaves the heap whole, and
  the message reads "It's ABCDEFGHIJKLM's turn."

## Board, district and shop names

* Where they are: the ARM9 table at `0x020BD770` points at the board data of
  overlays 4-18 (`english/tools/boardnames.py` reads it). The board's name is a
  26-byte field and each district's name a 16-byte field (seven characters),
  both copied as fixed fields at run time. The shop names are a table of
  pointers.
* Every screen that draws them was found by its code: the readers of the
  district records (`state+0x1A0`), the shop table (`state+0x1CC`) and the
  board name (`0x021BA780`). Each one's room came from the code (the width of
  its text sprite) and was then measured in an emulator:

  | Where | Name | Room |
  |---|---|---|
  | shop panel and the auction's copy, header | district | 70 px sprite, then the label エリア (now 90 px, see below) |
  | shop panel, grey box | shop | right-aligned at x 86; the box's inside starts at x 8 (77 px with 2 px kept clear) |
  | stock price panel, title | district | 113 px, and a 17-character `swprintf` buffer |
  | player status list, venture cards' area panel | district | 77 px sprites (75 px kept, the status list's column line is 1 px after) |
  | stock list, stock exchange | district | 12-pixel glyphs from x 2; the 5-digit price clears from x 62 (60 px) |
  | board rules panel | board | 132 px, centred |
  | messages ({0F}, {10}, {36}) | all | the message window |

  The stock list was the surprise: "Port Prospect" lost its last letters
  there. The price field is 5 digits because a stock price can reach 65535
  (`District_CalcStockPrice` caps it there), so it was not narrowed.
* Code changes:
  * [`hacks/strptr.s`](hacks/strptr.s): a name too long for its field is
    written to the boot-loaded block, and the field gets U+E000 and the
    name's address. Every routine that reads the characters of a string
    (drawing, measuring, inserting into a message, `wcslen`, `%ls`) follows
    it. Copying the field copies the address too. The suspend save stores
    the board's name, but nothing reads it back (the continue screen uses
    the board number), so an address there does no harm.
  * The same file adds a short form for the narrow tables: a district written
    `full|short` stores both addresses, and the stock list, the exchange, the
    status list and the area panel draw the short one. Short forms used:
    Light-Blue, Koopa, Buzzy, Cheep, Airstrip, Ricco, Sirena, Pianta, Gelato,
    Peach's Rm., Entrance, Audience, Throne, Gardens, Pt. Prospect, Circle,
    Boomerang, Armour, Quagmire, Rain Shrine, Charlock, Erdrick's, Dragonsb.,
    Cheese, Tunnel, Karakara, Beach, Nikomisky, Merazoma, Ul Otter, Cabin.
  * [`hacks/panels.s`](hacks/panels.s): the shop panel and the auction's
    shop panel no longer draw the label エリア ("district") after the name,
    and the name's sprite is 90 px instead of 70, centred in the header.
  * `english/tools/hacks.py` now also patches overlays (`PATCH_OV_BL`,
    `PATCH_OV_WORD`).
* `textcheck.py` knows each board string's kind and checks it against every
  screen above: the full name (90 px; 16 characters), the short or full name
  in the tables (75 px, and 60 px in the 12-pixel glyphs), shops (77 px) and
  board names (132 px). {0F}, {10} and {36} in messages now count as the
  widest name they can insert.
* Sources of the names (official English where one exists; checked on
  wikis of the series):
  * Castle Trodain (Dragon Quest VIII): Farebury, Alexandria, Port Prospect,
    Pickham, Ascantha.
  * Alefgard (Dragon Quest I, the current English names): Quagmire Cave, Kol,
    Sanctum, Shrine of Rain, Rimuldar, Tantegel, Galenholm, Erdrick's Hollow,
    Damdara, Cantlin. りゅうおうの城 is now Dragonlord's Castle, but that is too
    long for every screen (19 characters, 105 px), so it is Charlock Castle,
    the castle's name in the first English release.
  * Mt. Magmageddon: Dragon Quest items in their current English names: Fire
    Claw, Magma Staff, Flame Shield, Holy Embers (from Dragon Quest IV),
    Circle of Fire, Flame Armour, Fire Blade. 炎のブーメラン is now the
    Flametang boomerang, too long for the fields; it is Flame Boomerang, an
    earlier English name of the same item.
  * Robbin' Hood Ruins: Mini Medal and Dragonsbane; Moldy Bread, Big Bread
    and Storage Pot (after the English item names "Moldy", "Big" and
    "Storage" in Torneko: The Last Hope); Cheese Shield and Tunnel Staff, for
    which no English release was found, are plain translations.
  * Slimenia: the board's places come from the first Slime MoriMori game,
    released only in Japan. スーランの町 is Boingburg and しっぽ団 the Plob (their
    names in Rocket Slime); the rest are spelled from the Japanese: Karakara
    Spring, Boingburg Beach, Nokke Woods, Nikomisky Mine, Mt. Merazoma, Mio
    Roshtal, Ul Otter River. Shops テキ屋 Street Stall, まもの堂 Monster Shop.
  * Delfino Plaza (Super Mario Sunshine): Delfino Airstrip, Ricco Harbor,
    Pinna Park, Sirena Beach, Noki Bay, Pianta Village, Gelato Beach, Bianco
    Hills.
  * Bowser's Castle: Goomba, Koopa Troopa, Buzzy Beetle, Paratroopa (Koopa
    Paratroopa does not fit), Cheep Cheep, Hammer Bro, Spiny, Blooper.
  * Yoshi's Island: Red, Light-Blue, Yellow, Green, Blue and Pink Yoshi.
  * Peach's Castle: Peach's Room, Council Room, Entrance Hall, Audience Hall,
    Office, Throne Room, Peach Gardens (ピーチガーデン, as the Mario Kart DS
    course), Main Gate.
  * Plain translations: Mario Stadium (Catcher, Third Base, First Base, Left
    Field, Center Field, Right Field), Mario Circuit (Curve, Straight, Pit,
    Stands, Banking, Chicane, Hairpin Turn), Colossus (the statue's belly,
    hands, arms, chest, head and legs), Ghost Ship (Figurehead, Deck, Mast,
    Sail, Captain's Cabin, Wheelhouse), Super Mushroom (Shiitake, Matsutake,
    Eringi, Enoki, Shimeji). Super Mario Bros. keeps its WORLD and level
    names, which are already in Latin letters.
  * Shops: see `text/terms.md`. Four were shortened to fit the 77 px:
    Takoyaki Shop, Shroom Farm (キノコさいえん), Holy Water (聖水屋), Matsutake
    (まつたけ屋).
* Tested in an emulator (Castle Trodain): the shop panel's header and shop
  names, the stock list and the player status list. The widest names of the
  other boards were tried on the same screens in a test build (Flame
  Boomerang, Takoyaki Shop, Hero Memorial, Erdrick's Hollow, Light-blue
  Yoshi): all whole and inside their boxes. Not reached in the emulator: the
  auction, the stock exchange, the stock price panel, the area panel and the
  board rules panel (checked by `textcheck.py` from the code's widths).
* Not done yet: the headings drawn as graphics on these screens.

## Board names in the menus

* Where they are: overlay 1 (the menus) has its own copies of the board
  names, found by searching it for the Japanese names and then reading the
  code that uses each copy:

  | Table | Read by | How it is drawn | Room |
  |---|---|---|---|
  | `0x0223E78C`, two pointers a board | `SceneMapSelect_LoadMainGfx`, `MapSelect_MoveCursor` | two 70 px sprites, 10×10 font, centred | 70 px a line |
  | `0x0223FD20` | `SceneRuleSettings_LoadMainGfx` | 120 px sprite, 10×10 font, centred | 120 px |
  | `0x02240AB4` | `Score2_RebuildScreen` (records, rank per map) | 144 px sprite, 12-pixel font, centred, in a box | 140 px (the box is 144 px, x 56-199) |
  | `0x02242480` | `SceneTourMode_LoadSubGfx`, `Tour_SetupParkView` | 144 px sprite, 12-pixel font, centred, on a plate | 118 px (the plate's inside, x 67-189, 2 px kept clear) |
  | `0x021E519C`, `0x021E51A8` (literals) | `LobbyGroup_Draw2D` (wireless lobby: the board and its target, Trodain 10000 or Mario Circuit 18000) | 80 px sprite, 10×10 font, centred | 80 px |

  The 12-pixel sprites are measured by `Text_MeasureWidth`, which adds a
  column between glyphs, so `textcheck.py` checks them as message-window
  text. ARM9 also has the names in kana at `0x020B7DDC`-`0x020B7F62`
  (with ＳＭＢ１－１ and ルールせつめい), in records of 0x1C bytes; no code that
  reads them was found, so they are left as they are.
* Found in the code: the first name of each table is also the address that
  the overlay's StaticInit functions use as a structure base (for example
  `SceneRuleSettings_StaticInit` stores to `[0x0223FBF4 + 0x164]`), and the
  map select's empty second lines are shared strings, one of them the base of
  `SceneMapSelect_LoadMainGfx`'s data. Moving a string and changing every
  word that holds its address would have broken those. So `strings.py` got a
  third form, `*<address> <text>`, that changes only the named pointer word
  and puts the text in the boot-loaded block (identical texts share one
  copy). All 68 words in `text/strings/ov01.txt` use it.
* The names are those of the board data. The map select splits them into
  two lines of at most 70 px: Castle / Trodain, Mt. / Magmageddon, Robbin'
  Hood / Ruins, Yoshi's / Island, Mario / Circuit, Peach's / Castle, Mario /
  Stadium, Delfino / Plaza, Super Mario / Bros., Bowser's / Castle; Ghost
  Ship, Colossus, Slimenia and Alefgard stay on one line. The wireless lobby
  writes トロデーン without 城, so it says Trodain.
* Found in the emulator: on the map select only "Castle" showed.
  `MapSelect_DrawMain` draws the second line only when the board's word in a
  table at `0x022352E0` is nonzero, and draws a lone first line lower down.
  Five names that are one line in Japanese are two in English, so
  [`hacks/mapselect.s`](hacks/mapselect.s) sets their words to 1.
* Tested in an emulator: the map select (Castle / Trodain, Ghost Ship,
  Mario / Circuit, a locked board's ？？？？), the rule settings header
  (Castle Trodain), the tour mode plate (Castle Trodain) and the records
  screen's rank per map (Castle Trodain, Ghost Ship). The widest
  map-select lines, Robbin' Hood and Magmageddon, were tried in a test build
  in an unlocked board's place: whole and inside the panel. Not reached in
  the emulator: the wireless lobby (checked by `textcheck.py`). The widest
  name, Robbin' Hood Ruins, is 107 px in the 12-pixel font as `textcheck.py`
  counts it and 99 px in the 10×10 font.

## ThemeParkSysMsg (the menus)

* All 203 messages translated; #76, a row of あ that no screen was seen to
  show, is a row of A.
* The room for each message, from the code that opens its window (widths
  in tiles of 8 px) and, where marked, from the emulator:

  | Messages | Window | Room |
  |---|---|---|
  | 0 | opponent select, the small balloon (`MsgPanel_Init`, 10 tiles, one line; emulator: "Already chosen." lost "n.") | 78 px, 1 line |
  | 1-2, 26, 104-114, 116-120, 172-201 | the hub's message panel (26 tiles) | 206 px |
  | 3-25 | character profile: opponent select and Collection | 160 px, 5 lines |
  | 27-41 | board description beside the map preview (text from x 136, rings at x 245) | 106 px, 8 lines |
  | 42-65 | rule help (emulator: a second line is not shown) | 206 px, 1 line |
  | 66-69, 71 / 70 | turn-order slots: message panel of 24 tiles / text box of 18 | 190 px / 142 px |
  | 72, 74 / 73 | award announcement panels of 12 / 20 tiles | 94 px / 158 px |
  | 75, 77-83 | save prompts after a game (26 tiles), centred by hand as the Japanese is | 206 px |
  | 84-103 | award descriptions (12 tiles), always three lines | 94 px, 3 lines |
  | 115 | records, which Top 10 (22 tiles) | 174 px |
  | 121-149 | music titles: two sprites of 220 px, 12-pixel font, centred | 220 px |
  | 150-171 | character details (text from x 17, rings at x 235) | 215 px, 8 lines |
  | 202 | low battery (24 tiles) | 190 px, 4 lines |

* `textcheck.py` now also counts lines: a `limits.cfg` line can end in
  `lines=<n>`. The profiles, board descriptions and character details are
  long in Japanese and had to be shortened to fit their lines; the meaning of
  each is kept, and some details (a second clause, an aside) were dropped
  where there was no room.
* The music screen (`ColleBgm_SetTitleTexts`) reads pairs of message ids from
  a table at `0x022370AC`, one per track: a title and an optional second line
  (`0xC12B` = none). `TextSprite_SelectCell` gives a text sprite at most 7
  pieces of 32 px, so 224 px is the most any title could have. Two titles
  were too wide for 220 px: Young Yangus and the Mystery Dungeon (#132, under
  "Dragon Quest") is written "Young Yangus & the Mystery Dungeon", and
  "Super Mario World 2: Yoshi's Island" (#144) has no "(SNES)".
* Names: each place, person and game title was checked against the official
  English releases (listed in `text/terms.md`). Games with no English release
  keep a common English or romanized title: Young Yangus and the Mystery
  Dungeon, Slime MoriMori Dragon Quest: Shougeki no Shippo Dan. The Japanese
  スーパーマリオブラザーズ2 (FC) is Super Mario Bros.: The Lost Levels, and
  スーパーマリオUSA is Super Mario Bros. 2 (NES). Platforms are written NES,
  SNES, GB, N64, GCN and DS.
* The 2 px spacer glyph (`[16E]`) centres the save prompts as the Japanese
  does: spaces (4 px with the gap) and one spacer (3 px) where the rest
  allows.
* Tested in an emulator: opponent select (#0-#2, profiles), the map select
  description, the rule settings and every rule's help line, the character
  collection (profile and details of Slime, Yangus, Toad), the records
  screens (#114, #115), the member card (#104, #105), the member list (#175)
  and a whole new-member registration (#176-#178, #184-#188, #191-#199).
  Not reached: the music titles (locked on a new save), the results and
  awards after a game, friends, low battery; these are checked by
  `textcheck.py`.

## ThemeParkCharaMsg (the hub host and the menu help)

* All 72 messages translated. `tools/msgrefs.py` and the menu functions
  (`ScenePark_Update`, `Park_*MenuInput`, `SceneFriendCode_*`,
  `Park_Save*`) show them in the hub's message panel: 26 tiles, two lines,
  206 px a line, as `ThemeParkSysMsg`'s hub messages. #36 and #37 (saving)
  are also shown in the item trade window; they are short.
* The Japanese writes Wi-Fi with three logo glyphs (`[315][316][317]`) and
  Wi-Fiコネクション with three more (`[318][319][31A]`). The English writes
  Wi-Fi in the Latin font and Wi-Fiコネクション as Nintendo WFC, the short
  form Nintendo itself used for Nintendo Wi-Fi Connection.
* A line that waits for A ({48}) has the panel's arrow after it, 3 px past
  the text and 7 px wide (seen in an emulator), so `limits.cfg`'s
  `arrow=196` holds such a line to 196 px: #1 is "What do you want to
  play today?" and #49 "{47} is now registered.".
* Tested in an emulator: the main menu help (Tour Mode, Free Play), the
  greeting (#1), the collection menu help (#11, #19). The friend code,
  Wi-Fi and save messages are checked by `textcheck.py`.

## CardMsg and chanceEventMsg (venture cards)

* All 100 card faces and all 163 effect messages translated.
* Found in the code: a card's text is three text sprites, one per line,
  100 px each, in the 12-pixel font (`Chance_LoadCardImage` on the board,
  `ColleChanceCard_InitTexts` in the collection); the card's message is its
  id minus 1. Found in the emulator: the sprites start at x 84 in a dark box
  whose inside ends at x 175, so the box, not the sprite, is the limit.
  "Anywhere Card!" (89 px as `textcheck.py` counts it) ran from x 84 to x
  170, so 92 px keeps 2 px clear. The Japanese is at most 86 px.
* The effect messages are shown by `ChanceEvt_*` through
  `BoardMsg_ShowMsgAtBottom` and its kin, the windows `GameSysMsg` uses
  (236 px), and no English message has more lines than its Japanese one.
* Names: the Dragon Quest spells, items and monsters and the Mario items take
  their official English names (listed in `text/terms.md`). Bashiruura
  (バシルーラ) is Bazoom in most English releases (Blasto in Dragon Quest
  III and VIII). どこでもカード, a card the game lets a player keep, has
  no Fortune Street counterpart and is called the Anywhere Card.
* Tested in an emulator: two cards drawn in a free-play game on Castle
  Trodain, No. 100 ("Get 1 / Anywhere Card!") and No. 81 ("You cast /
  Fuddle!"). The other cards and the effect messages are checked by
  `textcheck.py`.

## shopMsg (the Dress-Up Shop)

* All 20 messages translated. #0-#9 are shown in the hub's panel; #10-#19
  in the shop, in a panel `MsgWin_InitPanel` opens with the same size (26
  tiles, two lines), so 206 px a line.
* The arrow after a {48} line holds those lines to 196 px (`arrow=196`,
  as `ThemeParkCharaMsg`): #1's second line is "using coins you saved in
  games.", whose arrow now stays inside the panel (seen in an emulator).
* Tested in an emulator: the hub's help line, the greeting (#0-#3), the
  menu help (#6, #7) and #18 on the sell screen.
* Not translated, and why: `MultiPlayMsg` (a lobby with warp pipes) is in
  the message file table, but no code was found that loads its messages
  (the `0xA000` values near it in overlay 1 are actor angles). `DLChildMsg`
  is shown by the DS Download Play child, which runs its own program
  (`files/dl/main.srl`) with its own font; that program is not yet
  disassembled.

## tutorial (the rule lessons)

* All 124 messages translated: the five lessons the hub's ルール説明 menu
  starts, taught by Jessica on a small board. The lessons are board scripts
  (`/script/tutorial/rule00.bin`-`rule04.bin`, path from
  `BoardCmdQueue_FormatScriptPath`); no code holds the message ids, the
  scripts do.
* Found in the code: script command 0x25 (`BoardCmdStart25_PrintMsg`,
  `BoardCmd_PrintMsg`) prints into the TextBox `BoardCmd_OpenTextBox` (ov00
  0x02209410) opens 22 tiles wide and 6 high: 176 px, 3 lines of 16. Command
  0x2A (`BoardCmdStart2A_ShowBanner`, `BoardBanner_Open`) shows each lesson's
  title (#0, #33, #63, #86, #106) in a 96 px text sprite at the top left.
* Found in the emulator:
  * Jessica's balloon holds 176 px a line, but the page marker (a quill)
    is drawn at the right end of the third line, from about 162 px in. "high,
    so you can invest often." lost "n." under it; "...stock, OK?" (159 px)
    just touched it. The Japanese third lines are at most 155 px. So
    `limits.cfg` gives the file 174 px, `lines=3` and `marker=158`, a new
    `textcheck.py` word: the most the last line may hold.
  * The title is centred on a pill about 90 px wide; the widest Japanese
    title is 87 px, so the titles get 86. A 141 px test title (wider than
    the 96 px sprite) left the screen white: the game hung.
* Words: the lessons' two named tricks, 株持ち増資 (buying a district's stock,
  then investing in its shops) and あいのり (buying stock in a rival's
  district to share in their investments), have no Fortune Street name. They
  are called stock-up investing and piggybacking. 総資産表 (the table on the
  lower screen) is the net worth table. いたスト, the series' short name, is
  written Fortune Street in full; #3, which explains the short name, says
  instead that the game is like a board game race. マークマス and the ［？］
  square are the suit squares and the Venture squares, as in Fortune Street.
* Tested in an emulator: lesson 1 (#0-#15), lesson 4 (#86-#105) and lesson
  5 (#106-#123, the widest title), each line read in its balloon.

## WiFiMsg (Wi-Fi, the wireless lobby, trades)

* All 160 messages translated. #126 and #127 are the developers' notes for
  a message not yet written ("the warning when the host / a guest
  disconnects on purpose"), translated as the notes they are.
* Found in the code: these messages go through `MsgPanel_ShowTypedMsg`.
  `MsgPanel_Init` passes its width and height in tiles to `TextBox_Init`,
  and `MsgPanel_ShowTypedMsg` starts the text one tile inside the frame, so
  the text gets the whole width: 26 tiles (208 px) or 28 (224 px), 4 tiles
  high (2 lines). The lobby, Wi-Fi and trade scenes use 28; the member
  confirmation, the lost-partner screen, the friend code and the download
  screen use 26. `limits.cfg` gives every message the narrower 206 px.
  #142, #143 and #158 are longer help texts of up to 9 lines; their window
  was not found, so they keep to 206 px and 9 lines, the Japanese's own.
* Words: Wi-Fiコネクション is Nintendo WFC (see `ThemeParkCharaMsg`), Wi-Fi
  コネクタ the Nintendo Wi-Fi USB Connector, おやき / こき the host / the
  guests, ダウンロード対戦 a download battle.
* Tested in an emulator: the lobby's friend code menu (#95-#98) and #7.


## casinoMsg (the arcade games)

* All 202 messages translated: the four games a casino square starts, the
  Itadaki Slot (いただきスロット, the name its logo spells in Latin letters;
  also the slot that decides the turn order), the Pipe Ladder (あみだドカン, a
  ladder lottery of Warp Pipes; no official name), the Monster Colosseum
  and the Silver Tarot. No reference to #61-#64, #70, #75, #117, #123, #124,
  #126, #130, #131, #142-#145, #174-#176 or #195-#199 was found in the code;
  they are translated all the same.
* Found in the code: every game types its text into one window, CasinoWin
  (arm9; `CasinoWin_Layout` 0x02054BE4). Its width in tiles is set per
  message, rounded to even, and the text starts at its left edge: 22 tiles
  for the slots, 24 for the Pipe Ladder's intro, 28 for the rest. A choice
  prompt shares its second line with the buttons. The tarot's effects
  (#162-#201) are shown on the board, 236 px. `limits.cfg` has a line per
  range.
* Fixed in code (`english/hacks/casino.s`):
  * `CasinoWin_TypeStep` passed gap 0 to `TextCanvas_PutNextChar`, so the
    Latin letters touched (the Japanese glyphs carry their own space). It
    now passes 1, as `TextBox_DrawNextChar` does.
  * The Colosseum's pick list draws each monster's name in a 96 px text
    sprite at x 40, its odds at x 112 and the bettor at x 160. The English
    names ran into the odds; the odds move 24 px right and the bettor 8.
    A wider name sprite garbled the list (its graphics are laid out for
    96), so the two names that are still too wide are shortened on the
    list only: "Liq. metal slime", "Inf. serpent". The messages take the
    names from another table (arm9 0x020B8180, {41}; spells 0x020B81B0,
    {43}) and have them in full; `textcheck.py` now measures {41} and {43}
    as the widest translated name and {42} (damage; attack values are at
    most 72) as 4 digits.
  * Learned on the way: `TextSprite_InitString`'s [sp, #4] argument is not
    a spacing but says the string is already glyph codes. Setting it to 1
    for the names turned them into garbage in the emulator. A type 1 text
    sprite already puts a gap between glyphs.
* The Silver Tarot's parchment (who, their faces, what happens) is text in
  overlay 22, not in casinoMsg: 24-character fields in 0x34-byte records
  that `TarotCaption_SetCard` runs through vswprintf into a 216 px sprite.
  `strings.py` got a new form for such fields, "@<address>/<size>", written
  in place whatever the Japanese length. The "who" lines end in 凸凸, which
  the UTF-16 table turns into "……"; the English ends them in "...". The は
  between the faces and the "what" line is left empty.
* Words: Dragon Quest monsters and spells take their official English names
  (listed in `terms.md`); the critical hit is "A terrific blow!"; the Mario
  items and enemies (Goomba, Warp Pipe, Piranha Plant, ? Block, Super
  Mushroom, Poison Mushroom) theirs. The tarot cards take their usual English
  names. ハートマーク is a Heart (the suit).
* Tested in an emulator (a test copy that starts an arcade game where a
  player lands): the Itadaki Slot (#0, #1, #16-#18), the Pipe Ladder's
  intro, the Monster Colosseum (#65, #66, #71, #73, #1, #16 and the pick
  list: "Liq. metal slime 10.0", "Restless armour 4.0", the bettor beside
  them, all inside the frame) and the Silver Tarot (a reading, The Sun and
  Judgement, and the parchment "A random player..." / face / "Gets level x
  10G."). The tarot cards' names and the parchment's だれ / どうなる tabs
  are drawn into graphics (`graphics/catalogue.md`). The players' names are
  still Japanese: the characters' names are not translated yet.

## TourMsg (tour mode)

* All 299 messages translated. 41 are never shown: 17 are blank (a
  full-width space, now a space), 24 are the developers' placeholders for
  talk not written ("ツアー1 2番目のマップの説明1", tour 1, second map, line
  1), translated as such ("Tour 1, map 2: talk 1"). Found in the code: a guide's talk before a map is
  `Tour_ShowGuideTalk` (ov01), message 0xC038 + 10 × tour + 5 × map + line;
  how many lines are shown comes from a table of the guide's motions per
  tour and map (ov01 0x0223931C, six words, 0x7F ending the talk), and no
  placeholder or blank line is ever reached.
* Windows, found in the code (`limits.cfg` has the details):
  * tour select, the guides' talk and the prompts: a MsgPanel 26 tiles by
    4 (`SceneTourMode_LoadMainGfx`): 206 px, 2 lines;
  * the course descriptions (#15-#25): a TextBox 26 tiles by 12, printed
    from x 3: 205 px, 6 lines;
  * after a tour (overlay 2): a new opponent's comment (#177-#190), a
    TextBox 24 tiles by 6 from x 5 (187 px, 3 lines); the unlock notices
    (#191-#266), a TextBox 26 by 4 from x 3 (205 px, 2 lines); the guide's
    congratulations (#277-#298), a MsgPanel 24 by 6 (`SceneEdLogo_Update`,
    190 px, 3 lines);
  * a tour's name (#267-#276): a 220-pixel text sprite on the suspend
    screen (`Park_NoSuspendData`'s caller in ov01).
* The Japanese centres the unlock notices with full-width spaces and two
  narrow blank glyphs ([14B], [16E]). The English does the same with spaces
  (4 px) and [16E] (3 px), worked out from the English widths, so each line's
  middle sits at x 104.
* The tours (DS only; no official English names) are named after the
  Japanese: the Trodain Playtime Tour (a pun in the Japanese, 遊んでーん),
  Yoshi's Exciting Stroll Tour, Thrills! Horror Adventure Tour, Mushroom
  Kingdom Memories Tour (Luigi's "memories with my brother"), Smitten! The
  Beauties' Tour, Genius! Great Wario's Power Tour, Let's Explore! Treasure
  Hunt Tour, Off Again! Legendary Hero Tour, To Legend's Land! Erdrick Tour
  (ロトの勇者 is the hero Erdrick) and Bowser's Castle! Title Showdown. They
  are shortened to fit the 205 px of the unlock notice they are put in.
* Words: the dress-up rewards are named with the official English names
  where there are some (Toughie for あらくれ, Shy Guy for ヘイホー, Bill
  Blaster for ほうだい, Bullet Bill for キラー, Morrie for モリー, Erdrick's
  Helmet and Erdrick Armour); they are the names of `avaterPartsName`.
  Platypunk's モジャ is kept only as an exclamation ("Mojah!").
* Tested in an emulator: the tour select talk ("This tour is the one we
  recommend for Fortune Street beginners."), the prompt "Shall we go to
  Castle Trodain?", the course description of the Trodain tour (6 lines in
  the box) and the turn-order help show whole and inside their windows. Not
  reached: the other tours, the unlock notices and the guides' talk after a
  tour (their widths come from the code).

## Character names (ARM9 0x020B47E4)

* Found in the code: the character table (`Chara_GetInfo`, 0x20 bytes a
  character) has two names. +4 (5 characters) is the name most screens show:
  `GameData_SetupPlayers` copies it to the player's data (+0x164), and the
  plates, the stock list, the auction, the turn-order and tour screens, the
  results and `{44}` read it from there. +0xE (8 characters) is the full
  name, copied to +0x16E: the opponent select screen and `{0C}` / `{0D}`
  (a player's name in messages) use it.
* The short name has 4 cells in the Japanese, and the labels are made for
  them: text sprites 40 pixels wide, centred. The Japanese fits its long
  names with glyphs that hold two kana (薔薇おう for りゅうおう, もも躊躇,
  ワル麒麟, 檸檬リン) and calls Donkey Kong "DK". Measured in an emulator with
  a test build: "Platypunk" in a tour's player label lost its first letter.
* The English short names are the names where they fit (40 px in the 10x10
  font, 42 px in the 12-pixel font; `limits.cfg`), and short forms for the
  four that do not: D.lord (Dragonlord), Prin. (Princessa), Platy
  (Platypunk), Gumdr. (Gumdrops). The full names are whole.
* The helpers have their own names in the Japanese table, not their kinds:
  ホイミン is Healie (the Healslime of Dragon Quest IV, by that name in
  Fortune Street too) and ジュエル is Gumdrops (the Goodybag's name in Fortune
  Street, from the Goodybag of Dragon Quest V). ジュゲム is Lakitu.
* Long names are stored as markers (`hacks/strptr.s`): the 4-character
  marker fits both fields, and the copies in the player's data carry it.
  `strings.py` now allows a marker in an ARM9 field, as it did in the
  overlays.
* Code changes, [`hacks/names.s`](hacks/names.s):
  * `TextSprite_SetString` no longer gives a centred string a negative
    offset: a string wider than its label starts at the label's left edge
    instead of losing its first letters (the sprite's cell is wider than the
    label).
  * `TextSprite_SetPlayerString164` (the stock list, the money panel, the
    auction and trade plates) draws a name as 2 x 2 glyphs, two characters a
    line, read straight from the player's data, so a marker or a 5-letter
    name came out wrong. A name that starts with a Latin letter is now cut by
    width: one line up to 26 px, else two lines of about the same width
    ("Pla" / "ty"). Japanese names take the game's own code.
* `textcheck.py` counts `{44}` as the widest short name and `{0C}` `{0D}` as
  the widest full name (Donkey Kong, 73 px), or 44 px for a player's own
  4-character name if that is wider.
* Tested in an emulator (Trodain tour): the player labels on the tour and
  turn-order screens show "Slime", "Toad", "Platy" whole and inside the
  labels; the board's player panels show them; the stock list shows "Pla" /
  "ty", "To" / "ad", "Sli" / "me" in its 2 x 2 name cells (before the 26 px
  one-line rule; "Toad" is one line now); "Slime got 20 shares in the
  Ascantha district!" shows the full name in a message.

## avaterPartsName (the dress-up items)

* All 186 names translated; 4 are the "　　　　？" shown for an empty slot,
  kept as they are (no word in them) and listed so the file is whole.
* Found in the code: the names are in three places.
  * `avaterPartsName` (message ids 0x8000 + n): the shop, sell, trade and
    collection lists (`AvatarShopBuy_DrawListRows` and the others), the
    equipped items and the trade picks.
  * An ARM9 copy (the pointer table at 0x020B81BC) that only
    `MsgCC45_InsertTableString` reads: `{45}` in shopMsg, WiFiMsg and
    ThemeParkSysMsg ("Buy the {45}?"). It is in `strings/arm9.txt`.
  * Twelve hairstyles and clothes for the member registration in overlay 1
    (the pointer table at 0x02243328, `NewMemberName_BuildSprites`: a
    centred 120-pixel sprite). They are in `strings/ov01.txt`; オーバーオール
    follows a pointer word with no zero before it, so its pointer is set
    instead.
* The lists give a name an 88-pixel sprite (a 96-pixel cell), and the coin
  icon comes 92 px after the name's start; the Japanese longest name is
  92 px (デイジーのスポーツ服). Measured in an emulator: the shop list starts a
  name at x 96 and draws the coin at x 188.
* Names: the official English names where the thing has one (the Dragon
  Quest and Mario wikis, checked one by one); otherwise translated as
  written. A character's own hat, hair or clothes take the possessive
  (Kiryl's Hat, Bianca's Hair, Mario's Outfit); a costume of a creature does
  not (Slime Mask, Yoshi Suit, Platypunk Cap), as in the Japanese, which
  writes the first with の or as a character's look. 服 is Outfit. Where 92 px is too little the
  name is cut down: D.lord (as the character's short name), Zenith for
  Zenithian, M.King for Metal King, Erdrick Armour, Steel Sword (はがねのつるぎ,
  its older English name), Godbird Staff, T.worth's Cane, Peach Gym Hair and
  Gym Wear (スポーツ), Pants Uniform and Skirt Uniform (学生服), and three use
  the narrow blank [16E] for a space (Hammer Bro Helm, Bill Blaster Head,
  Mario Soccer Kit). The ARM9 copy has no glyph code for [16E] and keeps the
  spaces; it is only inserted in messages, which have room.
* The tour rewards in `TourMsg` use the same names (Shy Guy Outfit, Morrie's
  Outfit, Erdrick Armour), and the WiFiMsg trade messages say "the" before
  `{45}` ("You got the {45}!").
* `textcheck.py` counts `{45}` as the widest name of the ARM9 copy.
* Tested in an emulator: the shop's buy list at the start (Princessa Hood,
  Luigi's Cap, Waluigi's Cap, each clear of its coin icon), the equipped
  items on the lower screen (Natural Hair, Jeans Style) and the member
  registration's hair and clothes (Natural Hair, Jeans Style; "Jeans Style,
  then."). The longest names (92 px) are not in the shop at the start.

## MultiPlayMsg and DLChildMsg (the link lobby and Download Play)

* `MultiPlayMsg` (21 messages): the link lobby's host, who has you pick a
  pipe and a mode, and the member-card and venture-card trades after a
  linked game. `DLChildMsg` (7): what the guest's DS shows in DS Download
  Play; #4 is a count (`{40}/{40}`) and #5 the eight-line note on what a
  guest cannot do.
* No window for either was found in the code, so the limits are the
  Japanese's own: the widest line (170 px) and the line counts (2, and 8 for
  DLChildMsg #5). Three messages were reworded to keep to them
  (DLChildMsg #2, MultiPlayMsg #13 and #14).
* Not yet seen in an emulator (it needs two linked systems).

## Board panels and hub notices (strings in overlays 0 and 1)

* Overlay 0 (`strings/ov00.txt`), each width read from the code that makes
  the sprite (TextSprite_InitString's width; 12-pixel font):
  * the suspend save panel (`SuspendSave_CreateSprites`): a 60 px title,
    so 中断セーブ is "Suspend"; 80 px labels (Date Played, Board, Target,
    Net Worth, Turns, Opponents); the date keeps the year/month/day order of
    the format string's arguments;
  * Options (`Options_Begin`): a 60 px title and 80 px items: Game Speed,
    Dialogue (セリフ設定, the speed of the characters' talk), Help Window;
  * the promotion panel (`EtcLevelPanel_Open`, `_Draw`): レベル and 賞金 are
    drawn 32 px before their numbers (x + 0x38 and + 0x58), so 賞金, the
    salary, is "Pay" ("Salary" is 37 px); the three bonuses and the total
    have 80 px (x 70 to 150): Base Bonus, Level Bonus, Shop Bonus, Total,
    as the Japanese names them;
  * the board's rules (`BoardRulesPanel_Open`): Target, Bankrupt (破産人数,
    how many bankruptcies end the game; %ld人 loses its counter), Clear
    Conditions, and ２位以上 / ３位以上 as Top 2 / Top 3 (a 44 px sprite).
* Overlay 1 (`strings/ov01.txt`): the name keyboard's and the friend code
  pad's errors (two 224 px lines each), the hub's low-battery notice (140
  px: "The battery is low."), the board select's Target (40 px), and the
  opponent select's bonus line: "<name> に勝ったら凸" (凸 draws as "…") is
  "<name> if beaten...", 勝利ボーナス is "Bonus Coins", and the 12 px 枚
  (the coins' counter, next to the panel's edge) is left blank.
* Seen in an emulator: the board's rules panel at the start of a tour game
  (Castle Trodain: "Target 12000G, Bankrupt 1, Clear Conditions Top 3", all
  inside the frame) and Options (the labels end before the buttons). Not yet
  seen: the suspend save panel, the promotion panel and the opponent
  select's new words (the opponent select itself was seen with the Japanese
  ones).
* Left as they are: strings no code draws (file names, the board names and
  character names overlay 1 keeps as lookup keys, the reserved names), and
  the ￥ / Ｇ / ％ unit strings.

## Character talk (msg/chara: AITalk*, OjamaTalk*)

* What it is: each opponent's lines on the board (22 files of 1245 message
  slots, about 300 of them used each) and the three helpers' (Healie,
  Gumdrops, Lakitu: 43 slots each). The same number is the same situation for
  every character: the low numbers comment on each board, others react to a
  shop, a fee, a promotion, a costume, and the high numbers are the tour
  mode's exchanges, where one character answers another under the same
  number. The files were translated one character at a time, each against
  the others' Japanese lines of the same number to find the situation, and
  the exchanges against the partner's English.
* Found in the code: `Mode14Obj_PrintTalkMsg` (ov00 0x021FEEAC) prints the
  line with `TextBox_PrintTalkMsg` at x 5 into the TextBox at 0x021BA080,
  which `BoardCmd_OpenTextBox` opens 22 tiles wide and 6 high: the rule
  lessons' balloon. `limits.cfg` gives the files the lessons' limits (174 px,
  3 lines, 158 px on the third). The loader (`Msg_LoadTalkString`) reads one
  message at a time from the file, so the files may grow.
* Each message starts with `{3A}`-`{3D}`, the speaker's expression and pose;
  `textcheck.py` now compares the codes' arguments too, so a changed
  expression is reported. `{0D}` and `{44}` insert a player's name, `{37}` an
  amount (written `{37}G`), `{36}` a board's name.
* Voices: each character's register follows the Japanese and the
  character's official English lines (Fortune Street and their own games):
  Mario's "Wahoo!", Bowser's "Bwah hah hah!", Waluigi's "Whee hee!", Donkey
  Kong's "Ook", Yangus's London speech. Yangus is his young self here (the
  game's profile names Young Yangus and the Mystery Dungeon), so others call
  him a boy. Puns are kept where English can carry them and otherwise
  replaced by one that does the same job; no catchphrase the Japanese does
  not have was added. Names follow `english/text/terms.md`; other proper
  nouns are the official English ones (e.g. Robbin' Hood for カンダタ, as the
  board is Robbin' Hood Ruins; Isle Delfino; Fire Claw), checked one by one.
* More voices: Alena's lines get a light touch of her Slavic accent
  ("Nyet?") and call her the Tsarevna; Platypunk talks like a small-time
  mobster ("see?", "youse"), as in Fortune Street, without its accent
  spellings; Bianca drops her g's and says "I reckon"; the Dragonlord uses
  "thou" for one opponent and laughs "Wah ha ha hah!"; Princessa's dog
  habits from her curse are "Sniff sniff", "Woof", and the Japanese
  narration in parentheses stays a parenthesis ("(She seems to be
  angry.)"). Gumdrops speaks the Japanese's Kansai dialect as a brash
  showman ("Splurgin'!"), Healie as a sweet child, Lakitu politely. Spells
  and monsters use their official English names (Frizz, Kaboom, Kazing;
  moosifer, wyrtle, funghoul), checked one by one.
* Where a line's situation could only be inferred (a costume, a card, an
  exchange's first speaker), it was read from the other characters' lines
  of the same number and translated so that it does not claim more than the
  Japanese.
* `[14B]`, a narrow blank glyph, became an ordinary space or was dropped.
* Tested in an emulator: Toad's opening lines on Castle Trodain ("Wow! What
  a big castle! / I'd love to make Peach's / Castle this big too!"), drawn
  inside the balloon.

## Menu labels drawn as sprites (park_main)

* What it is: the main menu's labels and those of its submenus (Dress-Up
  Shop, Collection, Link, How to Play, the suspend prompt), drawn as sprites,
  in two sets in `Other_scene/park_main/`: `v128_p_obj_u` (unselected, green
  on palette row 11, plus two greyed-out ones on row 13, among the panel's
  other parts) and `v128_p_obj_u_anm` (selected, orange on row 12).
* How they are made, found by drawing the cells (`tools/assets.py`'s cell
  reader): each label is a row of 16x16 pieces, one katakana or kanji each,
  taken from a shared set (the ー of ツアーモード is one tile used twice), at
  x positions that overlap by a few pixels, centred on x 56 of the cell.
  The selected label's animation switches between two cells: the second has
  every other piece one pixel higher or lower, so the letters bob. The
  pixels use index 1 and 9 for the outline (above and left, below and right),
  f, e, c, a, 6 from top to bottom for the fill, and d, b, 8, 6, 4 on its
  right and bottom edges.
* What was done: `english/tools/labels.py` rebuilds the cells listed in
  `english/graphics/labels.cfg` from one piece per letter, drawn from
  `english/graphics/labelfont.txt` (bold letters with 2-pixel strokes, drawn
  for this project, capitals 10 pixels high) and coloured by those rules. The
  pieces only the rebuilt cells used are freed and the letters take their
  place, so the tile files keep their size (48 letters in the 108 freed
  pieces of each set) and the other cells keep theirs. A new cell is centred
  where the old one was, keeps its palette row and priority, and the bobbing
  copy alternates +1/-1 from the right, as the originals do.
* Words: Tour Mode, Free Play, Dress-Up Shop, Collection, Link (通信; its
  help says "Link with other DS systems"), How to Play (ルール説明), Save/Quit;
  Buy, Sell, Dress Up, Back to Menu; Your Card, Friends' Cards (the help's
  word), Records, Items, Others; Wireless Play (マルチプレイ: nearby DS
  systems and Download Play), Wi-Fi Play, Wi-Fi Settings, Friend Codes; Basic
  Rules, About Shops, Making Money, Stock Tips, Without Shops (お店がないときは,
  "how to make money even without shops"); By Character (個人成績, "each
  character's game records"), Top 10, Characters, Venture Cards, Music (BGM);
  Get My Code, Add Friend; Continue and New Game (the help's "Continue from
  where you left off?" and "Start a new game instead"); Yes, No. The widest,
  Dress-Up Shop, is 90 pixels; the widest Japanese label was 116.
* The panel titles (メインメニュー, きせかえショップ, 通信, コレクション,
  ルール説明; cells 4-8 of `v128_p_obj_u`, palette row 10) are drawn the same
  way in their own colours (`style title`: white to beige, f, e, d from top
  to bottom, a dark brown outline): Main Menu, Dress-Up Shop, Link,
  Collection, How to Play. With them that set has 73 letters in 132 freed
  pieces.
* The small words of the choices (はい, いいえ, 終了する, メニューに戻る;
  cells 54, 55, 58, 59, palette row 0) are drawn the same way in white with a
  navy outline (`style small`): Yes, No, Quit, Main Menu. The balloon
  下画面で状況を見られるよ! (cells 50 and 51, which share their tiles) has its
  words inside the balloon's own pieces, so they are written into those
  pixels instead (`=[x,y,w,h] text`): the box is cleared to white and "See
  the lower screen!" (125 pixels of the 128) is drawn with the message font's
  letters (`english/font/latin12.txt`) in the balloon's navy with its
  blue-grey shadow.
* Tested in an emulator: the main menu with each label selected (orange,
  bobbing) and the others green, its title, the How to Play submenu with its
  title, and Yes / No under "Overwrite your save data. OK?" and "Keep
  playing?". The balloon was checked in the tool's preview only.

## The board's command menu (sys/obj/v64_menu_1)

* What it is: the seven icons the player picks from at the start of a turn,
  with their names under them (ダイス, かぶ, マップ, おみせ, データ, そのた,
  つうしん), and the rows of their submenus (競売に出す … 中断セーブ).
* How the names are drawn, from the cells' pixels: white letters (4), a grey
  shadow one pixel right and down (5) and a navy outline (6; 3 for the last
  three rows), the look of the 10x10 sprite font, 8 pixels high in 10 rows.
  The names of ダイス, かぶ, マップ are in the icon's own 32x32 piece; the other
  icons put a 32x16 name piece over the icon, and cells 7-10 show those name
  pieces alone. The submenu rows are two 32x16 pieces (32 + 16 for the last
  three), and the Japanese shares pieces between rows: お店を in お店を売る,
  お店を買う and お店を交換, の状況 in 自分の状況 and 全体の状況. Every tile of
  the file is used.
* What was done: `labels.py` writes the English into the cells' own pixels
  (`=[x,y,w,h]` entries after an `ink font=10 …` line) with the letters of
  `english/font/latin10.txt`, the patch's 10x10 font, drawn the same way:
  letter, shadow, outline. A word too wide for its box is set one pixel
  tighter per letter. Each cell's pieces are edited as copies: a piece an
  unchanged cell also shows (the name pieces of cells 3-6) stays where it is,
  the others are placed again among the tiles they free, identical pieces
  once. To fit in the same tiles, the rows share pieces as the Japanese does:
  `Sell|Shop`, `Buy|Shop`, `Trade|Shop` share Shop, `My|Status` and
  `All|Status` share Status (`|` puts the two words either side of the
  middle).
* Words: Dice, Stock, Map, Shops, Data, Other, Link; Auction, Sell Shop, Buy
  Shop, Trade Shop, Renovate (the messages' words: "Choose one of your shops
  to auction", "Choose a vacant plot to renovate"); My Status, All Status,
  Target (目標の確認; the rules panel's word for 目標金額); Options, COM Play
  (リリーフ: the messages say "Let the COM take over your turns?" and "COM
  control"), Suspend (中断セーブ).
* `--preview` takes this file's colours from `make assets`' drawing of the
  original cells (`palette assets`), as the game builds the palette at run
  time.
* Tested in an emulator: the icons at the start of a turn on Castle Trodain
  (Dice, Stock, Map, Shops, Data, Other). The submenu rows were checked in
  the preview only.

## The board's buttons (sys/obj/trans_menu_2)

* What it is: the words on the board's buttons: はい, いいえ, the shop
  trade's negotiation (条件を変更, 1軒, 2軒, 交渉, 差額を調整, 株情報, 中止,
  もどる, お金をもらう, お金を払う, 差額を0に), 株を売る, お店を売る, ストップ,
  おまかせ, the game speed (ふつう, はやい, 超はやい), 表示する / 表示しない,
  決定, キャンセル. White letters (1), a shadow (2) and an outline (3), 11
  pixels high: the message font's look with an outline.
* The tiles are inside the `.knce` (no `.knch`). `Sprite_WriteOam` copies a
  cell's pieces to VRAM only while it is shown, and the VRAM reserved is the
  largest cell's (`Knce_GetMaxCellObjBytes`), so the tile data may grow as
  long as no cell's pieces do: the English no longer shares the pieces the
  Japanese shared (株, を売る, 表示, お店を), and `labels.py` appends the 40
  units (1280 bytes) more that this takes, updating the block's size and byte
  count. Every piece keeps its size.
* Words, with the messages they match: New Terms ("Changing the terms"),
  One / Two (how many shops to trade), Offer, Difference ("Settle the
  difference"), Stocks, Quit, Back, Get Gold / Pay Gold ("Enter the gold
  you'll receive / pay"), Set to 0 ("The difference is now 0"), Sell Stock,
  Sell Shop, Stop, Auto, Normal / Fast / Fastest (the speed messages say
  normal, fast, very fast; Very Fast does not fit 40 pixels), Show, Hide, OK,
  Cancel. The speed row uses the 10x10 font: Normal is 33 pixels in the
  message font and the button has 32. `=[all]` gives a whole cell as the box.
* Checked in the preview only so far (the trade screens were not reached in
  the emulator).

## The board's key hints, page arrows and help bubbles (sys/obj)

* `trans_short_cut`: a button (Ⓧ Ⓐ Ⓛ Ⓡ Ⓨ) and what it does, along the
  bottom of the lower screen. `BoardButtons_SetLayout` picks them by layout
  (kind 0x23 + cell; positions from the table at ov00 0x022225FC). Small
  letters 4, shadow 5, outline 6 in the 10x10 font, like the command menu.
  * 株をもっている エリアへ移動 (L and R on the map: the districts where you
    own stock): "Go to your / stock areas", two lines in the 64 pixels the
    Japanese had. Cells 2 and 3 show the same word pieces, so cell 2 is drawn
    and 3 follows.
  * 9まい · 10まい (layout 7, with MAX): the stock count, in shares, when the
    game asks "You can buy (sell) up to N. How many?". The words have 32
    pixels beside the button and "9 shares" is 40, so the hint is the number
    alone: 9, 10.
  * 表示切替 "Swap view", 金額を入力 "Enter amount", 説明を表示 "Show info",
    リストを表示 "Show list".
  * 対象のマスへ移動 (layout 3: L and R while picking a square): "Go to
    target". The L hint (cell 8) and the R hint (cell 9) stand at the same
    place (68, 176): Ⓛ at x 0, Ⓡ at x 14, and one set of words at x 28, so the
    screen shows "Ⓛ Ⓡ Go to target". Each cell alone looks spaced out; the
    Japanese is the same.
  * 倍りつ↑ / 倍りつ↓ (the shop sale: `TradeSell_UpdatePrice` steps the price
    through multiples of the shop's value, `Num_NextMultiple`): "Ratio", with
    the arrow pieces kept. The box stops at the arrow, which lies on the word
    piece.
  * Two pieces overlap in cell 16, so the Japanese under the top one would
    show through a clear pixel: `clear=1` clears the pieces under the top one
    inside the box as well.
* `trans_info_memu`: もどる · つぎへ under the info screen's page arrows:
  "Back", "Next" (the arrow's point runs into the word's piece; the box
  starts under it).
* `trans_help`: the 15 bubbles that say what each command does. The words'
  pieces lie on the bubble's (outline pieces every cell shares, the same
  tile drawn twice, flipped, for the two halves) and cover only as much as
  the Japanese needed, 40 pixels in the smallest. The English runs past them
  into the bubble's pieces; as every cell is edited, each gets its own copy
  of a piece it changes (the tile data grows, the pieces keep their sizes).
  The inside of a bubble is an ellipse, so a rectangle cannot clear the old
  words without cutting the outline: `wipe=47bc` floods from the box's
  middle through the inside's colour (4) and the old words' (7, b, c),
  stopping at the outline (a, 6), and sets each pixel to `fill=4` in the
  piece on top there. Then two lines in the message font (letters c, shadow
  b), within the inside's width on those rows (52, 60 or 68 pixels by the
  bubble's size):
  Check / stock info · Roll / the dice · Sell stock / to the bank · View /
  the map · Auction off / your shop · Sell your shop / to a rival · Buy a
  rival's / shop · Trade shops / with a rival · Renovate a / vacant plot ·
  Check your / status · Check the / standings (全体の状況) · Check how / to
  win (優勝の条件) · Change / settings · Switch to / COM play (リリーフ, as
  the command's name) · Save and / suspend play.
* Lines in the message fonts now sit on the capitals' height (y 0 is their
  top) whatever letters they have, so a line with a descender is not lifted a
  pixel above one without.
* `--preview out.png --only <sprite> --scale 2` draws every cell of one
  sprite, so the cells that show the changed pieces without an entry of their
  own can be checked too.

## Drawn words: END!, BANKRUPT, the buyout notice, the closed-shop icon

* `labels.cfg` entries `<cell> @<name>` paint a whole cell from
  `english/graphics/art/<name>.txt`: rows of hex digits (the palette
  indices, `.` for transparent), as wide and high as the cell. Each pixel goes
  into the piece on top there; the pieces under it are cleared.
* `sys/obj/v64_20x24` cell 10, 終了!: the casino's Wi-Fi countdown
  (`CasinoCountdown_Init` loads this file with `wifi_casino`'s あと…秒) shows
  it when the time runs out. Drawn as END! in the letters of PAUSE, the cell
  beside it: a 2-pixel fill (4), a 2-pixel outline (6) with square corners
  that also fills the counters, 7 where a stroke turns a corner. The E is
  PAUSE's.
* `sys/obj/trans_winner` cell 2, 破産: the bankruptcy banner, beside the
  WINNER logos. Its palette row runs dark to light (4 is the darkest grey, 6
  mid, 9 b e lighter), so the letters are dark stone with light edges. Drawn
  as BANKRUPT, 144 x 48 like the cell: the menu labels' letters
  (`labelfont.txt`, plus a K drawn to match) at 2 x 3, a pixel thicker, then
  the 破産 shading: the bottom two rows of a stroke b, its right edge e, a
  short crack (9 7 7 7) in each letter, and a 2-pixel outline (6).
* `sys/obj/v64_icon` cell 15, このお店は / 5倍買いできます!!: the notice over a
  shop that may be bought out: "5x buyout / available!!" (the messages call
  it buying out, for five times the value). The pieces right of line 1 start
  lower down, so line 1 has 48 pixels and both lines centre on 48; an entry
  with no words (`=[48,14,32,10]`) clears the rest of the old line 2.
* `sys/obj/v64_smap` cell 9, 休: a shop closed for a turn, on the mini-map,
  8 pixels high. No word fits, so it is Zz ("resting", as 休 is), in the
  white strokes and dark right edge of the ? beside it.

## Words in the board's background panels (sys/bg/sys_m_bg)

* The board's stock, trade and auction panels are BG maps (`sys/bg/*.isc`)
  over one tile set, `sys_m_bg.icg` (768 tiles at char base 1, loaded once
  by `MainBg_Setup`). `EtcAreaSlotPanel_Open` loads its own tiles right
  after it, so the set cannot grow: new words must reuse tiles.
* `english/tools/bglabels.py` (run by `make english` after `labels.py`)
  reads `english/graphics/bglabels.cfg`: the tile set, every map drawn with
  it (`users`), the tiles the code names itself (`keep`), and per map the
  boxes to redraw. It clears a box to the panel colour, draws the words
  (the 10x10 font, with the outline only on the pink panels, as the
  Japanese is), and turns the cells back into tiles. A cell the same as a
  tile that stays (flipped or not) names that tile; any other gets a tile
  that only the rewritten cells named, then a blank tile no map names,
  then any tile no map names. Freed tiles nothing takes are blanked.
* Free tiles: `start_chat.isc` is left out of the users (no binary names
  it, so the game never loads it). The rules panel's frame
  (`BoardRulesPanel_Draw` -> `Board_DrawBgWindow`) is drawn from two cell
  tables in overlay 0 (0x022225FC, 0x02222610), tiles 131 132 195 196 and
  37 69 198 230; 131 and 132 are named by no map, so they are `keep`.
  Every map not redrawn is checked to draw the same as before.
* `kyoubai_miniinfo3.isc` is 4 x 2 (`Auction_DrawShopBox` copies it with
  `BgMap_CopyRect(.., 4, 2)` to BG2 tile 10, 0), not 8 x 1: the エリア tab
  over the auctioned shop. 26 pixels wide: Dist.
* Words (the Fortune Street terms of `text/terms.md`): エリア District,
  株価 Price, お店価格 Value, 買い物料 Fees, 増資あまり Max cap. (what may
  still be invested), 分け前 Comm. and 配当 Div. (28 pixels beside the
  icons), 現在のお金 Gold now, 買い値 Cost, 売り値 Proceeds (selling
  stock) or Price (the shop sale box), 取引後のお金 Balance, あげる店 You
  give, もらう店 You get, お店 Shops, お金 Gold, 合計 Total, 差額
  Difference, 現在の入札価格 Current bid, 売り出し価格 Opening bid,
  取引価格 Sale price, あと N 秒 Time N sec.
* 株価 UP!!! / 株価 DOWN! (`etc_kabuka_up` / `_down`): "STOCK UP!!!" would
  be 115 pixels in a banner 116 pixels wide inside, so STOCK has its own
  line and the original UP!!! / DOWN! move down. STOCK is drawn in their
  letters' style: 3-pixel strokes 16 rows high in colour 1, outlined in 2
  where a side touches and 3 where only a corner does (that rule gives the
  original D and O exactly). Art entries (`=[x,y,w,h] @name`,
  `english/graphics/art/stock_up.txt`, `stock_down.txt`) turn the old
  letters' colours (`wipe=123`) to the background and paint the art. The
  letter cells take the text's palette row (a or 9); the frame's purple is
  only in row 0, so STOCK starts on a tile row the frame does not reach.
* Checked in an emulator: the stock list (District, Price, Value, Fees,
  Max cap.).
* The shop panel at the top right of the board, shown when a player lands
  on a shop, is `mise.isc` (12 wide: お店価格, 買い物料, 増資あまり) with
  `mise_area_kabu.isc` (the 株価 tab) and `mise_area_moji.isc` (the エリア
  tab, the same cells as `kyoubai_miniinfo3.isc`). These maps, and
  `mise_owner`, `mise_mass`, `mark_mark`, `mark_win` and the `chance_*`
  maps, were missing from the users, so the tool gave their tiles to new
  words and the panel drew other panels' letters. With every map listed,
  the words need more tiles than are free, so the tileset is marked
  `merge`: a tile that draws the same as an earlier one (flipped or not)
  is dropped and its maps name the earlier tile (only the maps that change
  are written). `mise.isc` draws Value, Fees and Max cap. at the same place
  in their tiles as `kabu_area0.isc`, so the two panels share those tiles.
  The 株価 tab over the panel's top edge is drawn art (`tab_price.txt`,
  Price outlined as the Japanese, on the edge's own colours), and
  `mise_area_moji.isc` follows `kyoubai_miniinfo3.isc` (Dist.).

## The board's standings and status screens (sys/bg/info_all, info_my)

* The standings pages (`info_all_page1`-`3`, 32 x 19, 32 x 19, 25 x 18) use
  `info_all.icg`, 256 tiles that `InfoAll_Begin` loads over tiles 0-255 of
  char base 1, with `info_all.icl` in palette row 15 and the rows 0-3 and 6
  of `sys_bg.icl`. The status panels (`info_my_name`, `_property`,
  `_other1`, `_other2`, `_area`) use `info_my.icg`, 256 tiles loaded at
  char base 1 + 0x6000 (tile 768): their maps name tiles 768-1023, so the
  cfg gives `base 768`. Neither set can grow.
* New cfg options for these: a palette file may be placed in a row
  (`sys/bg/info_all.icl@15`); `top=1` puts the words at the top of the box
  instead of centring them (the words then sit where the Japanese did and
  descenders stay in the box); `bg=-1` keeps the pixels under the words.
* 位 after a rank (順位 column, the status panel's rank) is blanked: the
  number is drawn by the game, and an English ordinal suffix would change
  with it, so the box shows the number alone.
* Words: 順位 Rank, 名前 Name, レベル Level, お金 Cash, 株 Stocks, お店資産
  Shops, 総資産 Net worth, お店の数 No. shops, 株数 Shares, いただき回数
  Collected, ふりこみ回数 Paid out, そうがく Total, へいきん Average,
  株もうけ Stock gain, 目標金額 Target, ターン数 Turns; on the status
  panels 2位との差 Lead on 2nd, トップとの差 Behind 1st, もくひょう金額まで
  To target, 次の賞金 Next salary, エリア District, お店 Shops, 株 Stock,
  増資% Invest%. MAX stays.
* ターン数 sat in a groove; the groove's rows are drawn again in its
  colours (e, 9, f) before Turns is drawn on it with `bg=-1`.
* The results screen shows the same pages from its own set
  (`Other_scene/result_prize/result_info_all.icg` on BG2, palette
  `result_sys_bg.icl`): `result_info_all` is page 1 with page 3 under it
  (from tile row 19), `result_info_all2` is page 2. Some tiles have their
  colours moved up one, but the word cells use the same colours, except
  the turn bar (palette row 7), where white is colour 3. The words are the
  board's.
* Checked: every map of these sets not redrawn draws the same as before,
  and the kept tiles are unchanged.

## The board's lower screen (sys/bg/sys_s_bg)

* `SubBg_Setup` loads `sys_s_bg.icg` (512 tiles) into sub BG char base 0,
  which all four sub BGs use. Its maps: `sys_s_bg_map`, `sys_s_kabe`, the
  `asset_*` panel maps, and `wifi_icon` / `wireless_icon` (the link
  strength, copied by `AssetPanel_DrawBgAndMarks`; they were also listed
  with `sys_m_bg`, which only keeps their tiles there too).
* 休 is the badge beside a player whose shops are closed (player +0x1BA bit
  1, set by `Landing_SetStatusBit1AndPlayStrm2`: a shop pays nothing while
  it is set). `AssetPanel_DrawBgAndMarks` copies the badge from
  `asset_state` (10 x 6): 2 x 3 tiles per badge, by bit 1 休, 8 50%, 4 30%,
  0x10 100G, 0x20 x2, with a second row three pixels lower for the bounce.
  "Closed" does not fit in 16 pixels, so it reads Shut, drawn as art
  (`english/graphics/art/shut.txt`) in the badge colours: white 6, outline 9.
* `start_chat` (START / チャットする, Chat) names these tiles, though no
  binary loads it; it is redrawn so the set stays whole.
* The two リリーフ labels (tiles 203-207 / 235-239 and 261-265 / 293-297)
  and tile 72 are named by no map, and no run of their numbers is in the
  code, so they are `keep` and left as they are (`keep` takes ranges).

## The chat screen (sys/chat_bg)

* `ChatGfx_LoadFiles` loads `chat_bg.icg` (224 tiles) at sub char base 0;
  `ChatGfx_BuildCanvasScreen` numbers the drawing canvas's tiles from 224
  on (palette 15), so the set cannot grow and no code names its tiles.
* `chat_bg_cons` (32 x 4) is the button bar; `chat_bg_bell` and
  `chat_bg_clr` (8 x 3) are the Send and Clear buttons while pressed
  (letters 4, shadow 5). Words, in the message font as the Japanese is:
  チャット終了 End chat, 送信 Send, 絵を消す Clear (it wipes the drawing).

## Tour mode's panel (Other_scene/tour_mode/tour_bg_s)

* `tour_bg_s.icg` is loaded for both screens: `SceneTourMode_LoadMainGfx`
  (`mes_bg`, `tour_bg_u00`, `tour_bg_u01`) and `SceneTourMode_LoadSubGfx`
  (`tour_bg_s00`-`02`), so all six maps are its users.
* `tour_bg_s01`: 対戦マップ Board, 難易度 Difficulty, in the message font in
  the label colours (fill d, shade e, outline f), on the box colour 3.

## The last game's summary (Other_scene/t_save)

* `ScenePark_LoadSubGfx` loads `t_save_bg_00.icg` at sub char base 0 with
  `t_save_bg_00`-`02`. `_01` and `_02` are the same summary at two heights.
  The game draws the values over it; the labels stand right against them,
  as the Japanese do (new ink option `right=1`).
* プレイした日 sits on a dithered band: `wipe=36f fill=8` turns only the old
  letters' colours to the band's main colour, and `bg=-1` keeps the rest.
* Words: 前回のデータ Last game, プレイした日 Played on, マップ名 Board, 目標金額
  Target, あなたの総資産 Your net worth, ターン数 Turn, 対戦相手 Opponents.
  ターン目 after the turn number is blanked (the number then reads after
  Turn).

## The results screen's tally (Other_scene/result_prize/result_main_bg)

* `result_main_bg.icg` is BG1's set in `SceneResult_LoadMainGfx` (maps
  `result_main_bg`, `_bg2`, `_bg3`); `SceneEdLogo_LoadMainGfx` loads it too.
* The Japanese is antialiased dark lettering on light strips (colour d).
  The English is the message font in 1 with a light halo (outline b,
  shadow a). The strips' first two columns, where the old glyphs began, are
  cleared too.
* Words (the awards as in `text/terms.md`): 勝利ボーナス Win bonus, 三賞ボーナス
  Awards bonus, 特別賞ボーナス Special bonus, 目標金額ボーナス Target bonus,
  合計 Total (bold=1: each stroke a pixel wider, for the bold 合計), 所持コイン
  Your coins.

## The results screen's words (strings in overlay 2)

* Found by listing the UTF-16 strings that a word in the built overlay
  still points to: overlay 2 had no strings file, and every results page
  after a game showed Japanese. Now `strings/ov02.txt`, each width from
  the `TextSprite_InitString` that makes the sprite (12-pixel font).
* Seen in an emulator by ending a free-play game at once: the board
  scene's state (0x02228CD8) set to 7, its end, and the flag at +0x1B0
  set, which sends `SceneBoard_Update` to the results (scene table entry
  4 at 0x020BB780 + 4·16, `SceneResult_Enter`) instead of the hub. With
  the first player's cash and net worth (0x021BAA7C, +0xC; 0x2C8 a player)
  raised, the Coins Won page lists the opponents beaten.
* The three awards' names are those of their plates (Collector, Landlord,
  Investor); the special awards are named after what ThemeParkSysMsg
  87–103 says each is for (節約賞 Thrift Award, 株の花道賞 Stocks Only,
  お店道一直線賞 Shops Only, 世界制覇賞 Conqueror, …): 96 px as a title, 80
  px in the All Awards list.
* What each award counts (108 px over the four players' numbers): Total
  fees, Shop value, Stock gains, Shops owned, Fees paid, Times hit 777, …
  The units after the numbers are 12 px sprites: G stays, 軒 人 列 回 枚
  are blank, as the label names what is counted.
* The trophy no one won: 該　当　者 / 　な　し　 as No / winner; the winners'
  list's 該当者なし No winner and its labels at 60 px (Fees, Assets, Stock
  gain: Shop value and Stock gains do not fit there).
* Coins Won: Win Bonus and Target Bonus tabs, Target (設定金額), and a row
  per opponent beaten, "Mario defeated 25" (Xに勝ったボーナス: the name,
  then a 96 px sprite, then the coins). When the player beat no one the
  name's place says ざんねん賞, here Too bad (60 px).
* Tour mode's clear condition (`Result_BuildStageClearInfo`): swprintf
  into 20 characters, so at most 19: "To clear: 1st place" and "To clear:
  top %d" (the rank is 2 or more there). Not seen: it needs a tour.
* Left as they are: the name checks for 薔薇おう, もも躊躇, ワル麒麟 and
  檸檬リン, which swap in the long kana names; the English short names
  never match them, and they are shown as they are.

## Other strings found the same way

* Overlay 1: the record screens' award titles (`Score1_UpdateState2`,
  `Score1_RebuildScreen`, table at 0x02240448, 108 px), named as on the
  results; there お店道一直線賞 is お店一直線賞, the same award. A friend's
  member card (`MemberCard_SetCard`) has 勝, wins, after a number in a 10
  px sprite: W.
* ARM9: DS Download Play's name and line in a guest's list (the
  MBGameRegistry at 0x020BC158): Fortune Street DS, and "Mario and Dragon
  Quest / in a dream crossover" (ゆめのきょうえん), without punctuation, which
  `strings.py` would make full-width for this game's fonts; the guest DS
  draws them. Two card errors (data could not be saved / loaded, turn the
  power off and reinsert the card), three lines each: `strings.py` and
  `textcheck.py` now take `\n` as a line break (each line measured).
  No code names them by address.
* Left as they are, after a look at the code: にしじま (ov01 0x02241488) is
  compared with the name typed at name entry and never shown; ＨＯＮＯ,
  ＵＲＩ, ＡＵＣＭＡＸ are the string of message code {0E}, which no message
  uses; ドラクエ, ちゅうだん (ov00) and the lists of DK, ジュゲム, ホイミン,
  ジュエル (copies in many tables of overlays 1 and 2) are named by no code;
  the board scene's Ｇ is the gold sign.
* The ROM's banner, the DS menu's text: いただきストリートDS / SQUARE ENIX in
  all six language slots. `tools/banner.py` (a build step after the ROM is
  packed) writes Fortune Street DS / SQUARE ENIX into each and recomputes
  the banner's CRC-16 (checked against the original first). The icon is a
  picture and stays.

* The wireless item trade (`SceneAvatarTradeWl_Update`, ov01): when +0xA
  of its state is 5, it writes スライム into the first empty member slot's
  name sprite and キノピオ into the others (0x0223CB7C, 0x0223CB86; the
  sprites are 40 pixels, `TextSprite_InitString`): Slime and Toad, the names
  the rest of the game uses.
* A second scan, for strings in kanji alone too: every place in the built
  binaries that a word points to, holding text whose characters are all in
  the message font (`config/charmap.txt`), with no `\0\0` needed before it.
  It found six more, each drawn by the code, which earlier scans (kana, and
  strings after `\0\0`) had passed over:
  * `CardPulledOut_ShowError` (arm9): カードがぬけました。… (the Game Card
    taken out), worded as the other card errors; its string follows ASCII
    data, so the pointer word (0x02033840) is set.
  * 扉, `SquareType_GetLabel`'s label for type 20 (the doors of Bowser's
    Castle, with GameSysMsg 155 as its help): Door.
  * `TakeoverMenu_Begin` (ov00): リリーフ, the title sprite (60 px): COM Play.
  * The placing a tour stage needs on `BoardRulesPanel_Open` (the table at
    ov00 0x02222D5C): 優勝 beside ２位以上 / ３位以上 (Top 2, Top 3): 1st.
  * `LowBatteryPanel_Open` (ov00): でんちが　なくなってきました, a title the
    sprite measures and centres: Battery is running low.
  * `TradeSell_Begin` and `TradeBuy_Begin` (ov00): 倍 after the price
    multiple, one 10-pixel glyph: x (so "2x").
  Seen in an emulator, all inside their boxes: COM Play, 1st, the low-battery
  title, the price multiple (buying and selling) and Door. They were opened
  by setting the board's next state (0x02228CF0 +4), the placing or a label
  in memory, not by playing up to them. Not seen: the card error.
  The rest it found are copies left behind by moved strings, words in data
  that only happen to equal an address (struct bases, camera tables), and
  the lists already left as they are (the name checks, the unreferenced
  table of マリオ / ドラクエ / ちゅうだん at ov00 0x02224CA8, ジュゲム and the
  others).
## The member card (Other_scene/member_card/kaiin_bg)

* `kaiin_bg.icg` with `kaiin_bg_1` / `_2` (palette `kaiin_bg_jibun.icl` for
  one's own card, `kaiin_bg_tomodati.icl` for a friend's: the same colour
  numbers). The game writes the values into the white bars.
* Words: プレイ時間 Play time, 所持コイン Coins, 所持アイテム Items, クリアした
  ツアー Tours cleared (10x10 font on the blue tab), コメント Comment. The
  counters 枚 and 種 after the numbers are blanked; they reach the bars'
  edges, so the edge rows are drawn again in their colours (9, 1, 8).
* コメント's outline spills past its pink ellipse, so the ellipse is drawn
  again first: `art/comment_ground.txt`, 5 inside, 6 on the edge, 7 outside,
  from an ellipse fitted to the rows above and below the word (centre
  39.5, 152.5; half-axes 18.7 x 14.26). Comment then goes over it with
  `bg=-1`.
* The play time's colons (`hacks/timecolon.s`): each is a text sprite of
  ： (0xFF1A), right-aligned, between the hours, minutes and seconds. The
  English 10x10 font's colon is 1 px wide with a 3 px advance, where the
  Japanese one is 2 px wide in a 10 px cell, so the colon moved right
  until it touched the next number. The sprites' x positions in
  `MemberCard_Draw` and `ParkWelcome_DrawOam` (the member list's card, still
  and sliding in) are 4 px less, which puts each colon in the middle of its
  gap, 2 px from either number (seen in an emulator on the member list).
* The three green labels are bold (`bold=1`) with a solid dark-green
  outline (6) round them, so they read like the heavy Japanese ones. Bold
  widens each stroke a pixel to the right, except where that would close a
  one-pixel gap (the m), and then draws the outline and shadow again round
  the wider strokes.

## First-time setup (Other_scene/shoki_settei)

* `shoki_main.icg` (maps `shoki_main_0`-`4`, loaded twice by ov01) and
  `shoki_sub.icg` (`shoki_sub_0`-`2`, loaded by
  `SceneNewMemberName_LoadMainGfx`), palette `shoki_bg.icl`.
* おとこ Boy, おんな Girl (as ThemeParkSysMsg asks: "are you a boy or a
  girl?"): white, bold, on a dark pill; the blue panel uses colours 1-7 and
  the pink 8-f of the same palette row. The old words' outline reaches a row
  above the pill, wiped back to the panel's colour; inside the pill the old
  letters are wiped to its colour. Their smoothing uses the pill's and the
  panel's colours too, so bglabels gained `soft=` / `near=`: those colours
  are wiped only where they touch the old letters, and the pill's own edges
  stay. Each word is centred on its pill (blue x 40-103, pink x 152-215).
* 名前 Name on the name bar (`shoki_sub_1`, 16 tiles wide): white, navy
  outline, teal shadow. The old outline starts at x 11, so that column is
  blanked too.

## Name entry (Other_scene/name_input)

* `name_bg.icg` (`name_bg_1`-`3`): 名前 Name on `name_bg_3`, white with a
  navy outline and a lilac shadow on pale blue.
* `name_main_bg.icg`: the keyboards' tabs かな · カナ · 英数 · 記号 · 空白
  become Hira · Kata · ABC · Sym · Space. They are the same tiles on all
  four keyboards, so all four maps carry the words. The tab is 28 pixels
  inside its bevel; Space is 29 in the 12-pixel font, so all five use the
  10-pixel one. The kana keys stay: they are the characters the player
  types (`NameKbd_InputChar`).
* The chosen tab is the same tiles in palette 6 (orange), copied from the
  pieces in `name_parts.isc` by `NameKbd_Draw` (`BgMap_CopyRect`).
  bglabels gained `follow <isc>`: in such a map, a cell naming a tile that
  the rewritten cells all redrew the same way (and that no unrewritten
  cell of those maps names) gets the new pixels too. 40 cells follow, the
  five tabs.

* Its sprites (`v64_name_main_obj`, `english/graphics/labels.cfg`): the
  catalogue had them as drawn in colours the code never loads; they are
  shown with `name_main_obj.icl` (found by reading the sub screen's OAM and
  OBJ VRAM at name entry in an emulator and matching the title's tiles to
  the `.knch`). The title plate's 名前入力 Enter Name and コメント編集 Edit
  Comment (16-pixel pieces over a plate the cells share: 64 and 80 px, the
  member list's colours), the buttons' 決定 OK and キャンセル Cancel (white
  over the button cells; ル reached a column past its box, so the piece is
  cleared first) and the dimmed OK of cell 4. Seen in an emulator.

* The keyboard opens on ABC (`english/hacks/namekbd.s`): `NameKbd_Reset`
  chose layout 0 (かな) each time it opened; it now passes 2 (英数), which
  also draws the ABC tab as the chosen one. The comment editor uses the same
  keyboard, so it opens on ABC too. Seen in an emulator: both, and a new file's name
  entry starts on ABC with A under the cursor.

## The character introduction panel (Other_scene/free_char_select/fr_bg)

* `fr_bg.icg` (`fr_bg_1`, `fr_bg_char` 24 tiles wide, `fr_bg_total`):
  キャラクター紹介, a title in letters about 22 pixels tall, becomes Profile
  (the panel shows the chosen opponent's profile; Character Introduction
  is far too long at that size). `fr_bg_1` shows the same panel 5 tiles
  further right.
* bglabels gained `font=20`: the main menu labels' bold letters
  (`graphics/labelfont.txt`) doubled, a one-pixel outline round them, the
  strokes' right and bottom pixels in the shadow colour. 22 rows tall: the
  panel's inside exactly. Colours 8 (light blue), a, f (navy) on 4.

## The collection's character, card and music pages (Other_scene/colle_other)

* `colle_other_bg.icg`, all six maps loaded through `ColleOther_MakeFilePath`.
  `colle_other_bg` and `_bg_1` are 64 tiles wide, stored as two 32x32
  screen blocks one after the other: bglabels reads them 32 wide and 64
  tall, the right half under the left.
* キャラクター紹介 Profile (the same panel as free play's, `font=20`); 名前
  Name and 表情 Face (the six expression buttons beside it) in the 10-pixel
  font, the 12-pixel one being too wide for the 24-pixel tabs; 残り Left
  (chance cards not yet found, before the count and /100; the old word
  starts on row 171, so the box takes the whole strip, and at x 171, three
  pixels in from the border, where Left starts too); 曲名 Title over the
  music list.
* The music list's titles, `colle_other_obj1.knce`: one cell a track,
  white letters (1) shaded below (2) and outlined (3), 16 pixels high, the
  tiles inside the `.knce`. `ColleBgm` loads the file once for each of the
  list's five rows and reserves `Knce_GetMaxCellObjBytes` of VRAM for each,
  the largest cell's pieces (ワールドクリアファンファーレ→エンディング,
  184 pixels). So a cell can be made wider, up to that size: `labels.py`'s
  `grow=` (a cell's first ink) makes the cell again as one row of blank
  pieces from its left edge, 32 x 16s then a 16 x 16 and an 8 x 16, and
  refuses a cell larger than the largest. The titles are in the message
  font's 12-pixel look, from x 2 like the kana:
  Finale, Going Through the Plains, Battle Theme, Boogie-Woogie, Adventure,
  Rolling Dice, And Into Legend, Carriage March, Battle for Glory: Life or
  Death, Fun Casino, Gypsy Dance, Beyond the Horizon, Party Square, Castle
  Majesty: Royal Gavotte (城の威容～王宮のガヴォット), Robbin' Hood Ruins (カンダタ遺跡, as the board is named), Slime
  Goes; Overworld BGM, Underground BGM, World Clear Fanfare > Ending (the
  font has no arrow), World 7 Map (マップ7ワールド), Toad House, Ending,
  Bonus Stage BGM, MAP 1: Yo'ster Isle (no brackets in the font), Evil King
  Bowser BGM, Delfino Plaza, Castle BGM, (Hello, Happy Kingdom, already
  Latin), Yoshi's Island, Athletic, Mario Circuit, Mario Stadium. The
  longest, Battle for Glory: Life or Death, is 179 pixels.

## Item exchange (Other_scene/avatar_select)

* Main screen, `avaex_bg_00.icg` (maps `avaex_bg_00`, `_04`, `_05`):
  `ItemTrade_DrawMain` copies bands of `avaex_bg_04`, a 32 x 55 sheet: 4
  rows from row 7 + 3 x tab (the tab row with that tab chosen), 14 from row
  19 or 33 (the list), 2 from row 47-53 (owned or not, by tab parity).
* Tabs あたま · からだ · て · そのた: Head · Body · Hands · Other. The
  kana were white in a dark blob shaped round them, and て's blob is 12
  pixels wide: too narrow for Hands. So the blob is wiped and each word
  drawn white with a one-pixel dark outline, in a 34-pixel box on the
  tab's centre, a pixel below the tab's top. Filling the blob from the
  left (bglabels' `fill=-1`) smeared the light spot behind the big blobs
  into flat bands, so the spot is drawn again: every tab's is an ellipse
  20.5 x 7 on the tab's centre (x 44, 100, 156, 212, 56 apart), its middle
  2 rows above the old blob's bottom, fitted to the spot's edges the blob
  leaves showing (it matches all but a pixel or two at the edges). With
  `oval=cx,cy,rx,ry ovalc=N` a wiped pixel inside it becomes the spot's
  colour (2 green, 7 blue), any other the nearest colour on its row that is
  not the spot's. `soft=9a near=f` takes the blob's smoothing. The word's
  box runs a row lower than the blob (`top=1`, the blob's top row wiped
  on its own) so that Body's y has its outline under the descender.
* 持っていない Not owned (centred) and 持っている Owned (after its check box),
  both bands.
* 何を　わたしますか？ is in tiles no map names (the message window asks it).
* Lower screen, `avaex_bg_01.icg`: the partner's name is a text sprite at
  x 76 on the panel's bar (`ItemTrade_SetPickTexts`, +0x7C, the member
  record at 0x021BA810; names are at most 4 letters). After it: にわたすアイテム
  "gets these" (green panel, `avaex_bg_03`) and からもらうアイテム "gives
  these" (pink, `avaex_bg_06`), from x 118 where に and から began.

## The item trade lobby (Other_scene/avatar_trade)

* `atrade_bg_s.icg`, the lower screen's banner: ワイヤレス通信 Wireless,
  Wi-Fi通信 Wi-Fi, ダウンロードプレイ DS Download Play (terms.md;
  `atrade_bg_s01_dw` is loaded by no code, drawn all the same). Letters f
  with the dark outline 1 as their shadow too: the original's d is a shade
  inside the letters, and as a shadow it filled the W's gaps (and bold
  made W read as N).
* `atrade_bg_u.icg`: 交換相手を　選んでね Choose a trade partner on the
  20-tile prompt bar; 対戦メンバー Players over the waiting list (12 tiles
  wide), bold and outlined like the original.

## The item collection (Other_scene/collection)

* `colle_bg_04_01.icg` (maps `colle_bg_04_02`, `_03`): `_03` is a sheet
  like the item exchange's `avaex_bg_04`, with the same tabs in the same
  places, so they take the same entries (ellipses included). `_02` is the
  screen as first drawn, its tab row 24 pixels higher.
* 持っている Owned and 持っていない Not owned sit in the 66-pixel column left
  of the list, beside a check box of their own row. The last band ends a
  row before the map does, so its box is 11 rows high.
* The banner アイテムコレクション: Item Collection, drawn as the trade lobby's
  banner (letters f, outline 1, no bold).
* The list's No. is on the maps (it reads the same in English). The
  sample line after it, `9 アバターパーツアアア`, and the rows of ア and 料
  are in tiles neither map names, and stay.

## The shop (Other_scene/shop)

* `shop_bg_01.icg` serves maps `shop_bg_01`, `_03`, `_05`, `_07`, `_08` and
  the sheet `_09` (32 x 111). Its tabs and owned bands are the item
  exchange's pixels index for index (only the palette differs: pink and
  purple), so they take the item exchange's entries unchanged: the sheet's
  tab rows sit where `avaex_bg_04`'s do, its bands 448 rows lower; `_03`,
  `_05` and `_07` show the first tab row 40 rows higher, and Owned at row
  152.
* つけているアイテム: Now Wearing (shopMsg already says "You're wearing this
  item"), on the banner of `_01`. White on the orange bar, the dark
  outline as its shadow too, as on the trade lobby's banner (a light
  shadow closed the W). The original's light top row shows between some
  glyph tops on the row below; `soft=6 near=3` wipes those pixels so the
  fill does not spread them into a dash.
* The worn-item list's labels (`_01` blue, `_08` cyan; the same pixels):
  あたま · からだ · て · そのた → Head · Body · Hands · Other, white
  with the dark outline, centred in the label's pill (x 66-109, 32 rows
  apart).
* `0アバターパーツ名` is in tiles no map names; the items' names are text.

## The wireless lobby (Other_scene/lobby)

* `lobby_bg_u.icg` has no palette of its own: the code loads
  `lobby_bg_s.icl` with it (both in ov01's list and the arm9's).
* `lobby_bg_u0`: 対戦できる相手 Available Players, on the banner over the
  list, as the item collection's banner.
* `lobby_bg_u1` is the connection error screen (the arm9 loads it when the
  link is lost). 通信エラー! Link Error! (通信 is "link" as in the link
  lobby, terms.md): bglabels' big letters tripled (`font=30`, two pixels
  apart so the words fit the 192-pixel panel), orange with the shade 4,
  the dark 9 as a one-pixel outline and, with `halo=9 halor=2`, two more
  pixels round it: the original's thick border. The title sits in
  palette 13; the box's ground-only cells used 12, whose ground d is
  13's e, so the box sets `pal=13` and grounds them e. "!" was added to
  labelfont.txt.
* 通信が　切断されました: Connection lost. (WiFiMsg's "The connection was
  lost." is too wide for the pill), white with the navy outline.
* 対戦相手選択 and ロビー選択 (tile rows 12-13) are named by no map, and
  the lobby's code copies only whole maps (`BgMap_CopyRect` 32 x 24 from
  `lobby_bg_u1` and `map_select`): they stay.

## The copyright screen (Other_scene/title)

* `title_bg_sub00_1`: キャラクターイラストレーション：天野シロ, the one
  Japanese line among Latin ones. 天野シロ is Shiro Amano, the game's
  character designer. The line is drawn in the screen's own Latin letters:
  bglabels' `glyph <char> x0 x1 y` names a letter's columns in the map
  (its outline the columns either side), and a box whose words start with
  `%` sets those letters side by side, sharing an outline column, a space
  one blank column. The letters are cut from the ROM at build time, so the
  patch carries no copy of them. The lines above have no lowercase u, o or
  n, so the words are ones they can spell: Character art : SHIRO AMANO,
  after the screen's "DRAGON QUEST characters :" and its names in capitals.
* The title logo, `v128_title_obj_00`: one 240 x 128 cell of twelve 8bpp
  pieces, its own 255 colours. いただきストリート becomes FORTUNE / STREET
  (the series' English name; DS, the banner's DRAGON QUEST and SUPER MARIO
  stay). Both words are drawn 133 px wide (x 48 to 181), as the kana's two
  lines reach about as far right; the ® and Mario stay clear. `english/tools/titleart.py` draws the words in the kana's look,
  measured from the ROM: an inside white for its top 38% and then a row
  each of the kana's pinks (249, 41, 34, ... 65) down to magenta 69, a navy
  outline (128) about three pixels wide and a one-pixel white rim (254).
  It draws them at four times the size, and each pixel takes the nearest of
  the kana's own colours to the average of its 16, so the edges are
  smoothed with the original's in-between shades. The words sit behind the
  Slime and Mario as the kana did: the art (`art/title_logo.txt`, two hex
  digits a pixel) has `,,`, keep the ROM's pixel, for the Slime (to its
  rightmost dark outline pixel), Mario (from his leftmost), the (R) and the
  DS plate, so the file holds only the new words. Where the Slime's or
  Mario's outline now meets nothing, it gets the white rim the logo has
  elsewhere. Inter Black (SIL OFL) gave the letters' shapes; it is needed
  only to draw the art again.
* The cell's top-right 16 x 32 piece shows the first 512 bytes of the
  top-left 64 x 64 (a blank row of tiles both share), and the tile file has
  no room for a 64 x 64 more. So when the changed pieces do not all fit in
  free tiles, `labels.py` places them again each at its own tiles, which
  works if the tiles another piece still shows keep their bytes: FORTUNE's
  top is at y 8, below that shared blank row. Seen in an emulator: the
  title screen, its fade-in and PUSH START.

## The Itadaki Slot's pay table (casino/casino1)

* `casi1_bg_s.icg`, maps `casi1_bg_sd` (Dragon Quest boards) and `_sm`
  (Mario): the same tiles for the table, palettes that differ only in the
  background pattern's colours (d-f), so both maps take the same entries.
* The stock mark 株 (the messages' "stock marks") is redrawn as a rising
  chart arrow (`art/slot_stock.txt`, 21 x 20) on 45-degree lines (up,
  down, up into a right-angled head whose base is square to the last
  stroke, so the steps stay crisp), in the mark's own colours:
  the fill graded 7 (top) to 3 (bottom), the inner outline 1, the outer 2.
  The small red one before the payout is `art/slot_stock_small.txt` (red a,
  dark red b, outline 1). The reels' own mark is cell 8 of the sprite
  `v64_casi1_obj_0` (32 x 32, palette row 12, the same colour indices):
  `art/slot_stock_reel.txt`, the same arrow a third larger, painted by
  labels.py.
* 株5枚×Lv: 枚 is a counter, so the payout reads 5 × Lv: the row's own
  5, × and Lv, set closer with `glyph` lines and `%5 × Lv`.
* 1枚 under it (the Anywhere Card row, which pays one card): the yellow 1
  stays and 枚 becomes "card", blue as 枚 was. The cells right of x 119 use
  palette 0, so the box sets `pal=6` (colour 0 is see-through in both).

## The record screens (Other_scene/score)

* One tile set, `score_bg.icg`, draws every page of the records: 26 maps the
  code copies whole at the widths given in the manifest. Ten carry
  Japanese: the column buttons (項目 回数 確率 値 順位 名前 勝ち点 だれが
  だれに だれから ふりこみ額 いただき額 マップ名 価格, and 1位〜4位 破産
  over the placings), the row labels of the summary (総合順位 勝ち点, 試合数
  and 1位〜4位回数) and of the records page (最大いただき額 最大ふりこみ額
  いただき回数 ふりこみ回数 破産回数 破産させ回数 株もうけ額 最大お店価格),
  and the 回 / 位 drawn after the numbers.
* English: Item, Times, Rate, Value (値), Rank, Name, Points, Who, To, From,
  Paid, Collected, Board, Value (価格, the shop value, as お店価格 is on the
  board), 1st–4th and Bust.
  Rows: Overall, Points, Games, 1st–4th; Max collected, Max paid out,
  Collected, Paid out, Bankruptcies, Rivals bust (破産させ回数, the times the
  player bankrupted someone), Stock gain, Max shop value. The 回 and 位 after
  the numbers are blanked (the column headers say Times and Rank), and so is
  the 回 in the count bar of `score_bg_1_3u`, where there is no room for
  "times" after the number.
* The table cells use two palettes: label cells palette 6, value cells
  palette 5, whose colours a and 4 are 6's e and 3 (the two navy bands) but
  whose e and 3 are other colours. The row labels wipe the old letters and
  take the ground from the row beside them, so `bglabels.py` now takes that
  ground only from a cell of the same palette (else a label cell reached
  into a value cell and drew its a/4, teal and white, where the band is
  navy). No other set changes with it. Letters are colour 1 shaded 2,
  which are white and grey-blue in both palettes; the buttons are 4 shaded a
  on 9, as drawn.

## The staff roll (Other_scene/ending/staff_roll_00 – _05)

* Six tile sets with one palette file (`staff_roll_00.icl`): the job titles
  are palette 1 (cyan), the names and the section lines palette 0 (white),
  both colour 1 shaded 2 on black (3), in a ten-row kana font. 251 lines in
  all, found by their rows (`map` boxes 14 rows tall from two rows above
  each line, so neighbours 16 rows apart never meet).
* Redrawn in the message font (font=12), which has lower case and keeps the
  longest title, Dragon Quest Original Character Design, inside the screen.
  The company lines (TOSE, Think Garage, Nintendo) are underlined on the
  roll: a single colour-1 row two rows below the letters, a pixel wider than
  them each side. `under=1` draws that rule under the new words.
* The names are written in kana on the roll, family name first. They are
  romanised from that kana, given name first, in Hepburn without long-vowel
  marks (こう → ko, おお → o, ゆう → yu; えい stays ei): ほりい ゆうじ Yuji
  Horii, こんどう こうじ Koji Kondo, かねがえ とうむ Tomu Kanegae, おおかわら
  よしはる Yoshiharu Okawara, り ゆの Yuno Ri. Two readings were checked
  against the pixels: きくもと たかこ (か, not が: the same glyph as the か
  of かねがえ) and こうの けいご.
* Titles: 企画原案・監修 (きかくげんあん・かんしゅう) Original Concept &
  Supervision; がっきょく・かんしゅう Music & Supervision; ゲームきかく・せいさく
  Game Planning & Production; かぶしきがいしゃ Co., Ltd.; ゆうげんがいしゃ Ltd.;
  ～ぶ Division; QAスタッフのみなさん And all the QA staff; しっこうやくいん
  Executive Officer; りんり・こうせいたんとう Ethics & Review;
  ドラゴンクエストパートきょうりょく Dragon Quest Team Support; CO,プロデューサー
  Co-Producer. A role is plural where the roll lists more than one name
  under it.
* SQUARE ENIX STAFF and the copyright lines on `staff_roll_05_6` are Latin
  and stay. The last line, キャラクターイラストレーション：天野シロ, becomes
  "Character art : SHIRO AMANO" cut from the copyright lines' own letters,
  as on the title screen: the same font and lines, 3 pixels left and 24
  rows up, on a black ground (colour 3) where the title's is colour 0.

## Free play's rule settings (Other_scene/free_rule/v64_rule_main_obj_2)

* Seen in an emulator (free play, three opponents, a board, Change Rules).
  The title ルール設定 Rule Settings, in the banner's browns (palette row
  3: letters 1, shade 2, outline 3).
* The eight settings are green buttons (palette row 8; the chosen one row
  9, yellow): one button drawn by two pieces every setting shares (tiles 28
  and 32), and the word in two pieces laid over it, a pixel higher. The
  word pieces' ground is the button's own gradient, copied; the English
  makes it transparent so the button shows, and the word goes on it in
  white (8) with a grey shade (a) and a black outline (c), orange on the
  yellow row. 取り引き設定, 進行スピード and 空き地モード's word pieces
  run 64 pixels from x 1 or 2, past the button's right end (58): their
  whole width is cleared first, then the word drawn in the 47 pixels from
  x 9 that the others use. So the names are short, as ThemeParkSysMsg
  42-63 explain them: Order (順番決定: random, or the order chosen),
  Target (目標金額: preset or your own), Bankrupt (破産人数: one, two or
  three players), Arcade (カジノ設定: every game or only slots, the
  arcade being the casino, terms.md), Trading (取り引き設定: rivals offer
  trades and deals, on or off), Speed (進行スピード: the computer
  players'), Text (セリフ設定: the message speed), Vacant (空き地モード:
  how many shops start as vacant plots).
* The choices are pills, grey (row 6), red when chosen (row 4) and dim
  when not offered (row 10), every colour the same pieces: Random,
  Chosen (そのまま), Preset (オススメ), Custom (じぶんで), One, Two, Three,
  All, Slots (スロットだけ), On (あり), Off (なし), Normal, Fast, Fastest
  (超はやい), A Few (すこし), Many (かなり). ひとり and ふたり share their
  り piece, so One and Two each get a piece of their own from the freed
  tiles. Letters white (1) with shade 5, no outline (the kana had none).
* The two buttons: Play These Rules (この設定であそぶ) and Default Rules
  (デフォルトに戻す; Reset to Default is 83 pixels, the cell 80).
* The screen's text sprites, from strings in overlay 1
  (`strings/ov01.txt`): the top banner's 目標金額 Target, and the custom
  target's bonus panel: Bonus Coins, the number, and the line Paid / if net
  worth tops / target. (総資産が / 目標金額をこえていると / もらえるよ,
  three sprites of 40, 110 and 50 pixels). No bonus showed 無し in the 20
  pixels of the counter 枚 (blank in English, as on the opponent select):
  None is 27 pixels, so it reads 0. Three functions each have their own
  無し and 枚. The banner's 目標金額 follows a table of pointers, so it is
  written elsewhere and its one pointer word set.

## The other screens' sprite words (Other_scene, labels.cfg)

* Written into the cells' own pixels (`=[x,y,w,h]`) in each cell's own
  palette indices, read from the pixels of the kana they replace (letter,
  shading, outline, ground). Boxes count from the cell image's top-left,
  which is the leftmost piece's edge, not the cell's origin.
* New in `labels.py` for these:
  * `unit N` on the sprite line, for the files with no vNN_ in the name
    (`avaex_obj_00`, `colle_other_obj`, `colle_obj_04_00`: 128 bytes, as the
    manifest gives).
  * `solid=1`: transparent holes in the box are filled with the ground too.
    Buttons whose kana are drawn as outlines over holes (the results'
    もどる / つぎへ) need it, or the letters fall through to the frame piece
    under them.
  * `words=0,1,..`: only those pieces are written. The title banners of the
    opponent choice lay the words (pieces 0–2) over a banner piece both
    titles share; the results' buttons lay theirs over a frame piece every
    button shares. A letter that would land in another piece is an error.
  * `glow=<digits>`: the ground by distance from the new letters. The
    results' table headings (順位 名前 総資産) are white on a plate with a
    glow round the letters (7, 9, a, b, then c).
  * Moved pieces are placed largest first, so a big piece finds a whole run
    of free tiles before the small ones split them.
* Cells that share pieces at different offsets (a bobbing copy, a pressed
  button drawn 4 pixels left) are fine when the edit is the same in each;
  cells that stack the pieces differently are left to show the edited one.
* Item exchange: 装備中 Worn; Select item, Trade this; Yes, No. Trade lobby:
  Trading, End Trading, Joined, Play a Game, Item Trade, Waiting. Friends'
  cards: Friends' Cards, Enter Friend Code, Your Card, Add by Friend Code,
  Edit Name, Edit Code, Discard Card (Throw Away Card does not fit), Quit,
  Edit Comment, Back, OK, Cancel, Yes, No. Collection: Characters, Venture
  Cards, Prev, Next; Zoom, In, Out, Turn, Off (Remove does
  not fit), Wear, Touch, Yes, No.
* Opponent choice: Choose Opponents, Choose Board, Rank; the winged あと N 人
  banner reads Pick N (あと becomes Pick, 人 is cleared; the number is its
  own piece and stays). Pick Again (選びなおす; Choose Again does not fit).
  Download play: Play, Quit Link.
* Rules: Start Game, Change Rules, Set the target amount. Save: Member
  List (プレイヤーめいぼ; めいぼ is "member list" in terms.md), Remove
  (めいぼから消す). Results and records: Back, Next, Prev. Setup: Gender,
  Face, Item, Confirm, Like this?.
* Standings: 1位〜4位 keep their big numerals and 位 becomes st / nd / rd /
  th (the 4 is wider, so its suffix sits further right). Headings Rank,
  Name, Net Worth. Turn-order slot: Roll (数字; Number does not fit), Order,
  High, Low, and 1番 / 4番 as 1st / 4th.
* Prize screen (`v128_result_main_obj`): Yes, No, Save & Continue, Save &
  Quit, Don't Save, Next, Back to Menu, Play, Quit Link; headings Special
  Award, 3 Awards (三賞発表; terms.md's "the three awards", The Three Awards
  does not fit), Coins Won, All Awards. The medal plates' ゴールド シルバー
  ブロンズ are pieces over the plate, all in palette 8 but each in its own
  indices (gold: 1 outlined 5; silver: c shaded e, outlined f; bronze: 6
  shaded 8, outlined a). The wide plates show the same pieces.
* Record banners (`v128_score_obj`), worded as the pages' rows: Stats
  Table, Awards, Top 10, Overall Rank, Rank by Board, Bankruptcy
  (Bankruptcies is a pixel too wide), Rivals Bust, Max Collected, Max Paid
  Out, Collected, Paid Out, Max Shop Value, Stock Gain. 個人成績 and
  成績一覧 share the piece 成績, and the file has no free tile for a second
  copy, so that piece reads Stats in both: My Stats, Stats Table. The list
  under them has the same words; キャラ変更 Change Char.
* Member card (`v64_kaiin_obj`): Friend Code, Your Friend Code, Record
  (対戦成績), Next.
* Link lobby (`v64_lobby_obj_s0`): Make a Group, Joined, Connect via Wi-Fi,
  Quit, Yes, No, and the two panels, Wireless Battle and Download Battle
  (terms.md): "Battle friends / who each have a / Fortune Street DS / Game
  Card." and "... who don't have a ...", the red words where もっている /
  もっていない were. The panels' lines are one set of pieces; the download
  panel lays its lines 2–3 over them. New in `labels.py` for it: `pin=1`
  (a piece another edited cell leaves as it is stays at its tiles and that
  cell shows the change; without it such a cell keeps the original, which
  the help bubbles need) and an ink per box (each box takes the ink set
  before it, for a red word in a line).
* Award plates (`v128_result_award_obj`): いただき王 Collector, 証券王
  Investor, 不動産王 Landlord (the three awards, for shop fees, stocks and
  shop value: `wiki/coins.md`), and the seventeen いただき賞 1–17 plates as
  "Prize" before the number (the number is its own piece and stays; the
  end of 賞 that shares that piece is cleared).
* Dress-up shop (`shop_obj_01`): 装備中 Worn (the badge's old outline
  bumps above the word are cleared), the bars What to buy?, What to
  sell?, What to wear?, Yes, No, the buttons Buy, Sell, Wear, Off (はずす;
  Remove does not fit), the coin bar's Coins (its 枚 is cleared, as the
  count reads alone), and 回転 Spin under the L R buttons. The bars' line
  is eight rows high, too low for the descender of y in the 10-pixel font
  with its shadow, so the bar is cleared first and the words drawn a row
  higher with `keep=1`, new in `labels.py`: only the letters' own pixels
  are written and the bar keeps its edges. `shop_obj_00` and
  `shop_obj_00_anm` are not redrawn: the shop builds its sprite path as
  `%s/shop_%s_%02d%s` (`AvatarShop_MakeFilePath`) and every sprite load
  passes number 1, and no other code names them.
* Tour select (`v128_tour_obj_u0`): Choose Tour (ツアー選択, as the free-play
  titles), Players (参加者), Yes, No; CLEAR! is Latin already.
* The tour names (`v128_tour_font`, `v128_tour_font2`) are logos: one piece
  per kana, moved and recoloured frame by frame (a light running over a line,
  letters hopping, a long vowel stretching). Their colours are palette rows:
  rows 8-15 each hold one colour from light (index 1) to dark (5) with a dark
  edge (6): cyan, yellow, pink, orange, red, purple, green, white. Both tile
  files are full, so the English cells are built anew from `labelfont.txt`'s
  letters (the main menu's), in a new style `tour` drawn in indices 1-6 with
  a second edge on the right and bottom, like the kana's thick edge; one piece
  per letter serves every colour, as the colour is the row the piece is shown
  with. New in `labels.py` for them: `|` starts a second line, `{N}` shows
  the letters after it in palette row N, `^` lifts a letter 2 pixels,
  `centre x y` fixes the middle (the animated frames' own extents differ by a
  few pixels, so the words would shake), and `keepunits` keeps the pieces at
  the given tiles (the Beauties tour's sparkles, moved 40 pixels right over
  the shorter English). The names are TourMsg's (#267-#276), split over two
  lines as the Japanese is; the frames are generated (colours by word, as on
  the Japanese first frame, and the animations followed: どきどき flashing
  red, the light over ホラーアドベンチャー leaving it cyan, the light over
  思い出, the rainbow over ふたたび ぼうけんへ!, ロトの勇者 turning cyan from the
  left). Where the Japanese hops one kana at a time, the English hops a word
  at a time: a lowercase letter lifted alone reads as raised. Smitten!
  (メロメロ!) keeps each frame's own position and colour. The ? marks of a
  tour not yet open stay. New letters in `labelfont.txt`: K, x.
* The big titles are drawn whole, as art files (`english/graphics/art/`),
  by a new tool, `english/tools/bigart.py`: `labelfont.txt`'s letters scaled
  (2 wide; 2 or 3 high), then rings of colour around them by distance, as the
  logos are built (each art file's first line is the command that drew it).
  * 順番決めスロット (`free_slot/v64_jun_main_obj` cell 3): Turn Order Slot,
    letters 2x3 in the logo's own layers (row 6): the inside yellow to a white
    band and back (3, 2, 1, c), a red edge (a, b), a white halo (c), a dark
    edge (d, e, f).
  * The ending's おめでとう! and 全ツアー制覇 (`ending/v64_ED_rogo_s`, `_u`):
    Congratulations! and All Tours Cleared!. Their 14 cells show the same four
    pieces, each with the next palette row, and the rows hold one gold ramp
    (index 1 dark to 14 white, 15 the edge) turned round a step at a time: the
    shine is the palette. So the English face rises from index 6 to 14 from
    the top left to the bottom right, and the light runs over the words as the
    rows turn; the block's side (down and right, 3 pixels) is in 5 to 2.
  * The casino games' titles (`casino/v64_casi_logo` to `_logo4`, two words a
    sprite, `casino/casi_logo.icl` row 1): Itadaki Slot, Pipe Ladder, Monster
    Colosseum, Silver Tarot (terms.md), red to yellow and back (7-f) in the
    dark edge (1). Ladder is 84 pixels at the scale and its cell 80, so its
    letters are a pixel closer; a word with a descender (Pipe) sits higher.
* The Silver Tarot's cards (`casino/casino4/trans_casi4_obj_c00` to `c12`,
  file NN showing its card in cell NN) are 8bpp pieces, each card in its own
  256 colours; `labels.py` now writes 8bpp pieces too (a pixel is a byte).
  The name bar is the same indices on every card (ground 03, letters ff,
  shadow 55) and holds 58 pixels: the names as terms.md gives them without
  "The" (the kanji have none), and 運命の輪 as Wheel, the card's short name
  (Wheel of Fortune is 98 pixels). Hanged Man and Judgement close up a pixel.
* Its top screen (`v64_casi4_obj_u0`): Choose a card below! (下画面で
  カードを選んでね), the card slots' buttons Who? and What? (だれ, どうなる: 36
  pixels, What Happens does not fit even in two lines) and the words the two
  drawn cards make, Who and What Happens (WHO and WHAT HAPPENS in casinoMsg;
  font 10, a pixel closer, in the kana's orange).
* `sys/chat_open`: Chat (チャットする, under its START tab). `sys/wifi_icon`:
  the link-play wait sign 選択中… as Picking… (Choosing is 43 pixels at the
  closest, the box 37; the … has its own box and stays), and the casino's
  countdown あと [number] 秒 as Time [number] s.

## Prompts that open beside the key hints

* Most board prompts open centred and are sized to the text. Four use
  `BoardMsg_ShowMsgAt` at a fixed x instead, and their window wraps round
  to the left edge if it passes x 256 (seen with "Choose a district to sell
  stocks in."). The window ends about 14 pixels after the text (the
  Japanese 移動中は株を売れません。, 117 pixels, has a frame from x 90 to
  221).
* x 88 (`Bank_NoMoneyForStock`, beside the L/R hints of the stock list):
  GameSysMsg 19, 54, 56 and chanceEventMsg 147, 150 pixels: "Pick a
  district to buy in.", "Pick a district to sell in.", "No selling while
  moving." (seen in an emulator), "Raise which stock price?".
* x 64 (the shop sale and trade offers): GameSysMsg 67, 72, 75, 77, 172
  pixels: "How much will you sell it for?", "How much will you offer?",
  and "Changing the terms. How much / would you pay for (sell) this shop?".
  `text/limits.cfg` holds both limits.

## Words in 3D textures (english/tools/textures.py)

* A texture is changed in its own pixels (palette indices), so its palette
  and its model stay. `textures.py` finds a `.nsbmd` texture by name in the
  TEX0 block's dictionary (offset, size, format); a `masu/*.tximg` has its
  format and size shifts in bytes 0-2 (as `Tximg_LoadToVram` reads them) and
  its pixels from byte 8. All of these are format 3 (16 colours, 4 bits a
  pixel). `english/graphics/textures.cfg` lists the edits: rows cleared to
  their own colour, a fill, a line of the message font, or art.
* The COM banners (`sys/relief_1a` to `relief_5d`, リリーフ: a player whose
  turns the COM plays): each of the five comes in four colours, a to d,
  with the same pixels and only the palette (`relief_1a_pl` to `_1d_pl`)
  different, so one drawing goes into all four. Every row of a banner is
  one colour, so the kana are cleared row by row. The wording is that of
  GameSysMsg 111-114 (COM control, terms.md's COM for リリーフ): Press
  SELECT to end COM control. · COM control ended. You play next turn.
  (次ターンから 操作できます; "has ended" and "You're back in control" do
  not fit in 240 pixels) · Now under COM control. · Disconnected, so the
  COM is playing.; the message font in colour 1, shadow 2. The small
  banner (リリーフ中, 64 x 32) is COM in bold slanted letters, white (f)
  with a d edge as the kana were (`art/relief_com.txt`).
* The theme park's link lobby sign (`Other_scene/park_main/park_07.nsbmd`,
  texture `p_07_29keiji`, palette `p_07_29keiji_pl`): つうしんロビー as Link
  Lobby (terms.md), the message font in gold (3) with a brown shadow (4) on
  the panel's dark colour (6); WELCOME under it stays. With the glow ring
  WELCOME has, the line would be 13 rows, and the sign has 12.
* The board squares (`masu/masu.tximg`, 256 x 256): 均一 under 100G (every
  fee 100G, CardMsg's "Flat-Fee Day") is FLAT, in the colours of UP and OFF
  beside it (rows 2, 2, 3, 4, 4, 5, 5, outline 7, edge 1); the 休 badge (a
  player's shops shut, as the panel's Shut badge) is SHUT in the 休's colour
  rows (2, 3, 4, 9, 5, 6) on its plate (7, edge 1); 休 cut out under the bed
  (the take-a-break square) is REST, cut out the same way (c, right edge d,
  outline 8, edge e). Drawn as art (`art/masu_flat.txt`, `masu_shut.txt`,
  `masu_rest.txt`).
* Tested in an emulator: a board (Castle Trodain) draws its squares from the
  edited texture as before, and the link lobby (main menu, Link) shows the
  sign as Link Lobby over WELCOME.

## The opponent choice's stamp (free_char_select/v128_fr_obj_u, v64_fr_obj_u)

* Cell 15 (animation 16) is a round red stamp with one kanji, most likely 決
  (decided). `FreePlay_PickThreeOpponents` starts the banner sprite on
  animation 19 minus the number picked (19-17 are あと3人 to あと1人), and
  the screen shows the stamp over each opponent already chosen, beside the
  message "Taken." (seen in an emulator). Only a short word fits in its 19
  pixels, so it reads OK: the ring stays, the inside is cleared to its
  ground (e) and the letters are in the ring's red (a)
  (`english/graphics/art/fr_stamp.txt`; both copies have the same cell).
