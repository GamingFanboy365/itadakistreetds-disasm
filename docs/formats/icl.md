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
| `func_020325BC(path)` | to the heap. The heap copy then goes elsewhere: OBJ/BG **extended palettes** (below), palette RAM through the copiers below, or code that changes colours at run time |
| `func_02052910` | palette animation: starts a task (`func_02042E0C`) that rewrites `count` colours of one OBJ slot (main or sub) over time |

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
`tools/gfxrefs.py --ext` lists the call sites. One wrapper builds its path
with sprintf: `ov01_func_021D0134(engine, slot, count)` uploads
`/Other_scene/shop/Ava.icl` as OBJ extended slot `slot` of that engine (shop
avatars). gfxrefs models it (`EXT_WRAPPERS`) and counts each call with
constant arguments as an upload in the caller.

## Copying a heap palette into palette RAM

The board (ov00) loads its palettes to the heap (`ov00_func_021D80BC` keeps
pointer + size pairs in the struct at `0x02228F6C`) and copies them with
four helpers that take `(src, offset, size)`:

| helper | target |
|---|---|
| `func_02005334` | main BG palette |
| `func_020053E0` | main OBJ palette |
| `func_02005388` | sub BG palette |
| `func_02005438` | sub OBJ palette |

They copy with the CPU when `size` is 0x1C or less, else with DMA
(`func_02009E80`). The chat (`func_0209C19C`) and the shop
(`ov01_func_021D10D4`) use them too. `ov00_func_021D6D48` copies `sys_bg.icl` to main BG and
`sys_m_obj.icl` to main OBJ; `ov00_func_021D6F1C` copies `sys_bg.icl` to sub
BG and `sys_s_obj.icl` to sub OBJ.

## Colours changed at run time

Some code rewrites part of palette RAM while a scene runs: message windows
(`func_02051CBC` copies colours 0–3 of a window's slot from the table at
`data_02051D24`), palette animations (`func_02052910`) and direct writes in
the board code (player colours and others, listed in
`config/asset_rules.txt`). The extractor counts those entries as unknown in
every function of the module, so nothing drawn with them is verified.
