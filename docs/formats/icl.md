# `.icl` — palette

111 files. Raw BGR555 colours, no header: `u16` per colour, bits 0–4 red,
5–9 green, 10–14 blue. Most are 512 bytes (256 colours); a few are short
(6–480 bytes).

The game loads them in several ways (see `tools/gfxrefs.py`):

| call | what |
|---|---|
| `func_020326B4(path, dest)` | whole file to `dest`, usually palette RAM (`0x05000000` main BG, `0x05000200` main OBJ, `0x05000400` sub BG, `0x05000600` sub OBJ) |
| `func_020327A4(path, offset, dest, size)` | `size` bytes from `offset`; used to pick one 16-colour row at run time, e.g. Monster Colosseum `casi3_obj.icl` |
| `func_02032724(path, dest, size)` | the first `size` bytes |
| `func_020325BC(path)` | to the heap. The heap copy then goes elsewhere: OBJ/BG **extended palettes** (below), or code that changes colours at run time |
| `func_02052910` | palette set-up with its own handling; the extractor does not model it |

## Extended palettes

Some scenes put a 256-colour palette into an extended-palette slot. Each
call site has the same shape:

```
buf = func_020325BC(path)
GX_ResetBankFor…ExtPltt (wrapped)     ; map the bank to the CPU
upload(buf, offset, 0x200)
GX_SetBankFor…ExtPltt (wrapped)       ; give it back to the engine
```

| upload | target |
|---|---|
| `func_02005CCC` | main OBJ extended palette (`func_02005C84` / `func_02005D38`) |
| `func_02005D94` | sub OBJ extended palette, `0x068A0000 + offset` (`func_02005D7C` / `func_02005DF8`) |
| `func_02005BCC` | main BG extended palette (`func_02005B2C` / `func_02005C3C`) |

The SDK's `GX_SetBankFor(Sub)OBJExtPltt` also sets the ext-palette bit in
DISPCNT, so 8bpp sprites then take their colours from extended slot
`attr2 >> 12`, not from normal palette RAM. This is how the free-play
character portraits (`fr_cha.icl`), trophies (`score_trophy.icl`), player
faces (`shoki_avatar.icl`) and others are coloured.
`tools/gfxrefs.py --ext` lists the call sites it can trace. One more site,
`ov01_func_021D0134`, builds its path with sprintf and is not traced.
