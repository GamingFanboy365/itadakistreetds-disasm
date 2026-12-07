# `.txplt`: raw 3D texture palette (`masu/`)

Four files in `masu/`: `masu.txplt`, `masu_ue.txplt`, `mise.txplt` and
`4_col_suji.txplt`. The only loader is `MasuTex_Load` (via `Txplt_LoadFile`
and `Txplt_LoadToVram`).

| offset | size | field |
|---|---|---|
| 0 | 4 | `size`: bytes of palette data |
| 4 | `size` | BGR555 colours |

`Txplt_LoadToVram(txplt, addr, out)` stores the palette address in `*out`,
copies the `size` bytes at +4 to texture palette VRAM with `GX_LoadTexPltt`
and returns `size`. When `MasuTex_Load` allocates (its second argument is
non-zero), the address comes from `NNS_GfdAllocFrmPlttVram(size, 0, 0)`.

| file | bytes | `size` | kept at (`MasuTex_Load` object) |
|---|---:|---:|---|
| `masu.txplt` | 516 | 0x200 | +0x10 |
| `masu_ue.txplt` | 516 | 0x200 | +0x14 |
| `mise.txplt` | 516 | 0x200 | +0x18 |
| `4_col_suji.txplt` | 100 | 0x60 | +0x2C |

Two uses are read in the draw code. `BoardMap_DrawNumberPanel` draws the
`masu.tximg` texture with the palette at +0x10. `BoardMap_DrawNumber` draws
the `4_col_suji.tximg` digits with the palette at +0x2C plus 0x40 bytes. Both
write `TEXPLTT_BASE` as the address >> 4 (>> 3 for the 4-colour format), as
the hardware expects.
