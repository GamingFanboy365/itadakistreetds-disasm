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

A message id used by the code is `(file_index << 12) | string_index`; the file
index selects a path from the pointer table at `0x020B85E8`.

## Character codes (u16)

* `0x0000` – end of string.
* `0x0001`–`0x007F` – control codes, dispatched through the 128-entry handler
  table at `0x020B84A4` by `func_02050E88`. Codes `0x3A`–`0x3D` take one u16
  argument (stored into the message context). Meaning of the others: TODO.
* `0x0080`+ – glyph indices into the message font (`code - 0x80`), see
  [font.md](font.md). `0x014A` is the full-width space.
