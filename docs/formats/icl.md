# `.icl` — palette

111 files. Raw BGR555 colours, no header: `u16` per colour, bits 0–4 red,
5–9 green, 10–14 blue. Most are 512 bytes (256 colours); a few are short
(6–480 bytes).

The game loads them in several ways (see `tools/gfxrefs.py`):

| call | what |
|---|---|
| `File_LoadTo(path, dest)` | whole file to `dest`, usually palette RAM (`0x05000000` main BG, `0x05000200` main OBJ, `0x05000400` sub BG, `0x05000600` sub OBJ) |
| `File_LoadRangeTo(path, offset, dest, size)` | `size` bytes from `offset`; used to pick one 16-colour row at run time, e.g. Monster Colosseum `casi3_obj.icl` |
| `File_LoadToMax(path, dest, size)` | the first `size` bytes |
| `File_LoadToHeap(path)` | to the heap. The heap copy then goes elsewhere: OBJ/BG **extended palettes** (below), palette RAM through the copiers below, or code that changes colours at run time |
| `PalAnim_Start` | palette animation: starts a task (`PalAnimTask_Create`) that rewrites `count` colours of one OBJ slot (main or sub) over time |

## Extended palettes

Some scenes put a 256-colour palette into an extended-palette slot. Each
call site has the same shape:

```
buf = File_LoadToHeap(path)
GX_ResetBankFor…ExtPltt (wrapped)     ; map the bank to the CPU
upload(buf, offset, 0x200)
GX_SetBankFor…ExtPltt (wrapped)       ; give it back to the engine
```

| upload | target |
|---|---|
| `GX_LoadOBJExtPltt` | main OBJ extended palette (`GX_BeginLoadOBJExtPltt` / `GX_EndLoadOBJExtPltt`) |
| `GXS_LoadOBJExtPltt` | sub OBJ extended palette, `0x068A0000 + offset` (`GXS_BeginLoadOBJExtPltt` / `GXS_EndLoadOBJExtPltt`) |
| `GX_LoadBGExtPltt` | main BG extended palette (`GX_BeginLoadBGExtPltt` / `GX_EndLoadBGExtPltt`) |

The SDK's `GX_SetBankFor(Sub)OBJExtPltt` also sets the ext-palette bit in
DISPCNT, so 8bpp sprites then take their colours from extended slot
`attr2 >> 12`, not from normal palette RAM. This is how the free-play
character portraits (`fr_cha.icl`), trophies (`score_trophy.icl`), player
faces (`shoki_avatar.icl`) and others are coloured.
`tools/gfxrefs.py --ext` lists the call sites. One wrapper builds its path
with sprintf: `AvatarEdit_LoadPalette(engine, slot, count)` uploads
`/Other_scene/shop/Ava.icl` as OBJ extended slot `slot` of that engine (shop
avatars). gfxrefs models it (`EXT_WRAPPERS`) and counts each call with
constant arguments as an upload in the caller.

## Copying a heap palette into palette RAM

The board (ov00) loads its palettes to the heap (`ov00_func_021D80BC` keeps
pointer + size pairs in the struct at `0x02228F6C`) and copies them with
four helpers that take `(src, offset, size)`:

| helper | target |
|---|---|
| `GX_LoadBGPltt` | main BG palette |
| `GX_LoadOBJPltt` | main OBJ palette |
| `GXS_LoadBGPltt` | sub BG palette |
| `GXS_LoadOBJPltt` | sub OBJ palette |

They copy with the CPU when `size` is 0x1C or less, else with DMA
(`MI_DmaCopy16`). The chat (`func_0209C19C`) and the shop
(`Gfx_LoadObjPaletteFile`) use them too. `ov00_func_021D6D48` copies `sys_bg.icl` to main BG and
`sys_m_obj.icl` to main OBJ; `ov00_func_021D6F1C` copies `sys_bg.icl` to sub
BG and `sys_s_obj.icl` to sub OBJ.

## Colours changed at run time

Some code rewrites part of palette RAM while a scene runs: message windows
(`TextBox_SetPosAndColours` copies colours 0–3 of a window's slot from the table at
`data_02051D24`), palette animations (`PalAnim_Start`) and direct writes in
the board code (player colours and others, listed in
`config/asset_rules.txt`). The extractor counts those entries as unknown in
every function of the module, so nothing drawn with them is verified.
