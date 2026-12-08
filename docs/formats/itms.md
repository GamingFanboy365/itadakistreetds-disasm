# `.itms` — message containers (`msg/*.itms`, `msg/chara/*.itms`)

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | char[4] | magic `itms` |
| 0x04 | u16 | `count` – number of strings |
| 0x06 | u16/u32 [count+1] | start offset of each string (first is 0, last = data size), relative to the end of this table |
| … | u16[] | string data |

The offset table is **u16** in the system message files (`msg/*.itms`, loaded
by `func_02050BFC`) and **u32** in the character-talk files
(`msg/chara/AITalk*.itms`, `OjamaTalk*.itms`, 1245 / 43 slots, many empty).
`tools/msgtool.py` detects the width automatically.

The character-talk slots are grouped into talk branches; the branch tables
and the per-character `.ena` counts are described in [ena.md](ena.md).

A message id used by the code is `(file_index << 12) | string_index`; the file
index selects a path from the pointer table at `0x020B85E8`.

## Character codes (u16)

* `0x0080`+ – glyph indices into the message font (`code - 0x80`), see
  [font.md](font.md) and `config/charmap.txt`. `0x014A` is the full-width
  space, `0x014B` a half-width space.
* `0x0000`–`0x0050` – control codes. `Msg_ExpandControlCodes`
  (`func_02050E88`) calls `gMsgControlCodeHandlers[code](out)` for each one.
  Handlers that insert text take their argument from a va-list whose pointer
  is kept at `0x021BA070`, and append a UTF-16 string through
  `Msg_AppendUtf16String`, which converts each character with
  `Font_Utf16ToGlyph`. ASCII letters, digits, space, `+` and `-` are
  supported there, so Latin player names already work.

Counts are over all 38 `.itms` files, skipping the parameter word that
follows codes 3A–3D (`Msg_ExpandControlCodes` reads it as data, not as a code).

| Code | Uses in data | Meaning |
|---|---:|---|
| 00 | – | end of string |
| 01 | 10913 | new line |
| 02–0A, 4B | 0 (4B: 1, in G1) | `MsgCC_Nop`: dropped during expansion |
| 0B | 0 | insert string at `0x021BBC94` (same as 39, which is used 12 times) |
| 0C | 96 | insert name of player *arg* |
| 0D | 2004 | insert current player's name |
| 0E | 0 | insert the constant UTF-16 string at `0x020BD818` (`ＨＯＮＯ`) |
| 0F | 26 | insert district name *arg* |
| 10 | 8 | insert square/shop name *arg* |
| 24 | 9 | insert string `0x020B69D0[arg]` |
| 37 | 18 | insert target amount (number) |
| 3A–3D | 6993 each | carry an inline u16 parameter, stored in the message context (`ctx + code*2 - 0x4C`); used at the start of every character line (portrait/expression?) |
| 41 | 55 | insert string `0x020B8180[arg]` |
| 44 | 150 | insert a character's name |
| 48 | 451 | page break: wait for a button press |
| 2E, 35 | 1 each | insert the constant strings `ＵＲＩ` (`0x020BD822`) and `ＡＵＣＭＡＸ` (`0x020BD82A`) |
| 2A, 3E | 0 | 2A: next argument as a number; 3E: no-op (unlike 3A–3D it takes no parameter) |
| others ≤ 0x50 | few | insert numbers / names; see the handlers in `asm/arm9` |

How the character-talk slots are grouped and chosen is in [talk.md](talk.md).
