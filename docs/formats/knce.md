# `.knce` — sprite cells and animations ("KnCE")

241 files. A `.knce` describes metasprites: each **cell** is a list of OAM
entries, and each **animation** is a list of (duration, cell) frames. Pixel
data is in the matching [`.knch`](knch.md), or (in a few files) in a third
block inside the `.knce` itself.

Loaded with `Knce_LoadFile(path)` (to the heap). `Sprite_InitFromKnce(ctx, knce)`
sets up a sprite context from it. The layout below is read off that function
and the accessors next to it (`asm/arm9/main_02000000.s` … `main_02030254.s`).

All values are little-endian.

## Layout

```
0x00  char[4]  "KnCE"
0x04  block    animations
      block    cells
      block    tiles (optional)
```

Each block starts with its own `u32` size (the size word is included), so the
next block starts at `block + size`. `Sprite_InitFromKnce` stores
`ctx+0x04 = file+4` (animations), `ctx+0x00 = that + size` (cells) and
`ctx+0x08 = that + size` (tiles). `ctx+0x30` is cleared when the tile block's
size is 4 or less, meaning "no embedded tiles".

### Offset tables (animations and cells)

```
+0x00  u32  block size
+0x04  u16  offset[count]   relative to the start of the block
```

`count = (offset[0] - 4) / 2`, because the first entry starts right after the
table (`Sprite_GetCellCount` for cells; a block of size 4 has none).
Entry `i` is at `block + offset[i]`
(`Sprite_GetAnim` animations, `Sprite_GetCell` cells).

### Animation

```
+0x00  u8   end mode      (ctx+0x18, read by Sprite_GetAnimEndMode)
+0x01  u8   loop frame    (used by end mode 1)
+0x02  u16  frame count
+0x04  frames[count]:
       u16  duration
       u16  cell index
```

`Sprite_StartFrame` starts frame `i`: it stores the cell index (`ctx+0x20`) and
`duration << 12` (`ctx+0x24`). `Sprite_AdvanceAnim(ctx, step)` adds `step` to a
timer (`ctx+0x28`) and moves to the next frame once the timer reaches the
duration. After the last frame the end mode decides:

| mode | effect (`Sprite_AdvanceAnim`) |
|---|---|
| 0 | stop: clears the playing flag (`Sprite_StopAnim`) |
| 1 | jump to the loop frame (`Sprite_LoopAnim`) |
| 2, 3 | nothing (the last frame stays) |

The duration unit therefore depends on the `step` the caller passes. The
extractor's GIFs assume one unit = 1/60 s.

### Cell

```
+0x00  u16  part count
+0x02  parts[count]:
       u16  attr0, u16 attr1, u16 attr2     (OAM attributes)
```

The attributes are standard NDS OAM: attr0 y (signed 8-bit), 8bpp flag
(bit 13), shape (bits 14–15); attr1 x (signed 9-bit), flips (bits 12–13),
size (bits 14–15); attr2 tile number (bits 0–9) and palette (bits 12–15).
Part 0 is drawn on top.

When the game builds OAM (`Sprite_WriteOam`), it adds per-sprite values to
attr2:

* priority `ctx+0x13 << 10`
* palette `ctx+0x12 << 12`
* tile `vram_offset >> shift`

`vram_offset` is where the tiles were loaded (`ctx+0x2c`, see
[`.knch`](knch.md)). `shift` is the global halfword at `0x020D4220+0x7c`, set
by `Sprite_SetOamTarget` through `ObjVram_GetTileShift` from the OBJ VRAM mapping mode in
DISPCNT. So one tile number is **32 << mode bytes** (32, 64, 128 or 256),
whatever the scene set.

### Embedded tiles (optional third block)

The same header as a `.knch` after its magic: `u32 size, u16 8, u16 byte
count`, then the data.

These tiles are not loaded up front. `Sprite_WriteOam` builds OAM for a sprite
with embedded tiles (`ctx+0x30` = 1). Whenever the sprite's dirty flag
(`ctx+0x34`, set when the cell changes) is set, it copies each part's tiles
to VRAM with `CopyQueue_Add32`:

* source: the embedded data + `(attr2 & 0x3FF) * 32`
* size: the part's count of 32-byte units × 32. The count comes from the
  table at `0x020B46B4`, indexed by shape, 8bpp flag and size, so an 8bpp
  part counts double.
* destination: the OBJ VRAM base stored at `0x020D4020+0x274` (main
  `0x06400000` or sub `0x06600000`, set by `Sprite_SetOamTarget`) plus the
  sprite's running offset

Only the tiles of the cell on screen are in VRAM. The tile numbers in
these cells always count **32-byte** units, whatever the mapping mode.

## Notes

* The `v64_` and `v128_` file-name prefixes look like the tile unit
  (64 or 128 bytes). 181 such files have cells that use tile numbers other
  than 0. With the prefix's unit, the cells of all 181 fit their tile data,
  and in 175 they end exactly at its end (the other 6 have 32–96 spare bytes).
  For files without a prefix the unit is not known from the file. How the
  extractor picks one, and what it counts as evidence, is in
  [graphics.md](graphics.md).
* Some sprites change palette slot at run time through `ctx+0x12`, e.g. the
  Monster Colosseum monsters (see `config/asset_rules.txt`).
