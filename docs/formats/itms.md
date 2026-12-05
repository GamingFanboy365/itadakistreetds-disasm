# `.itms` — message containers (`msg/*.itms`, `msg/chara/*.itms`)

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | char[4] | magic `itms` |
| 0x04 | u32 | `count` – number of strings |
| 0x08 | u16[count] | **end** offset of each string, relative to the data start |
| 8+2·count | u16[] | string data |

String *i* spans `[end[i-1], end[i])` (with `end[-1] = 0`) from the data start
`8 + 2*count`. The loader (`func_02050BFC`) reads 6 bytes (magic + low half of
`count`), then `count+1` u16s, so its table is `{0, end[0], end[1], …}`.

A message id used by the code is `(file_index << 12) | string_index`; the file
index selects a path from the pointer table at `0x020B85E8`.

## Character codes (u16)

* `0x0000` – end of string.
* `0x0001`–`0x007F` – control codes, dispatched through the 128-entry handler
  table at `0x020B84A4` by `func_02050E88`. Codes `0x3A`–`0x3D` take one u16
  argument (stored into the message context). Meaning of the others: TODO.
* `0x0080`+ – glyph indices into the message font (`code - 0x80`), see
  [font.md](font.md). `0x014A` is the full-width space.
