# `.tximg`: raw 3D texture image (`masu/`)

Two files, both in `masu/`: `masu.tximg` and `4_col_suji.tximg`. The only
loader is `MasuTex_Load` (via `Tximg_LoadFile` and `Tximg_LoadToVram`).

| offset | size | field |
|---|---|---|
| 0 | 1 | texture format (`GXTexFmt`) |
| 1 | 1 | S size code (width = 8 << code) |
| 2 | 1 | T size code (height = 8 << code) |
| 3 | 1 | 0 in both files (not read) |
| 4 | 4 | `size`: bytes of texel data |
| 8 | `size` | texel data, as the hardware takes it |

`Tximg_LoadToVram(tximg, addr, out)` stores bytes 0, 1, 2 and the texture
address `addr` in `out` +0, +4, +8 and +0xC, and copies the `size` bytes at +8 to
texture VRAM with `GX_LoadTex`. If the format byte is 5 (4×4 compressed), it
also loads the `size / 2` bytes that follow the texel data to
0x20000 or 0x30000 (for `addr` below or at/above 0x20000) +
(`addr` & 0x1FFFF) / 2, the texel-index area that format needs. Neither file in
the ROM uses format 5.

The draw code (`BoardMap_DrawNumberPanel`, `BoardMap_DrawNumber`) builds the
`TEXIMAGE_PARAM` register from those four words:
`format << 26 | addr >> 3 | S << 20 | T << 23 | 1 << 29`. The bit positions are
those of the SDK's `REG_G3_TEXIMAGE_PARAM` fields (format, S size, T size,
colour 0 transparent), which is how bytes 1 and 2 are known to be the size
codes.

| file | bytes | format | size | data |
|---|---:|---|---|---:|
| `masu.tximg` | 32,776 | 3 (16-colour palette) | 256 × 256 | 0x8000 |
| `4_col_suji.tximg` | 8,200 | 3 (16-colour palette) | 256 × 64 | 0x2000 |

Both file sizes are 8 + `size`. The palettes are in [`.txplt`](txplt.md) files.
