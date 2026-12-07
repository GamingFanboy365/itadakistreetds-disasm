# Pack containers: `.arc`, `dl/*.ca` and pack `.bin` files

Several files hold a list of other files behind a plain offset table. The
game reads them one entry at a time through `PackFile_LoadEntry`
(arm9 0x020324D8).

## Layout

All values are little-endian.

| offset | size | field |
|---|---|---|
| 0 | 4 | `n`: number of offsets that follow |
| 4 | 4 × `n` | `offset[0]` … `offset[n-1]`, from the start of the file |
| … | | zero padding up to `offset[0]` (the `chara/` files pad to 0x20) |
| `offset[i]` | `offset[i+1]` − `offset[i]` | entry `i` |

There are `n − 1` entries; `offset[n-1]` is the end of the data (the file
size). This is how the code reads them:

* `PackFile_SeekEntry(pf, i)` (0x02032524) reads the two u32s at file
  offsets `4 + 4*i` and `4 + 4*(i+1)`, seeks to the first and returns their
  difference.
* `PackFile_LoadEntry(pf, i, align)` allocates that many bytes with the given
  alignment (0x10 from every caller), reads the entry and flushes the data
  cache.

The leading `n` is never read by the game. The layout above (sorted offsets,
the last one equal to the file size, zero padding) holds for every `.arc`,
every decompressed `dl/*.ca` and the nine `.bin` files below.

## Contents

Most entries are standard Nitro 3D files, recognised by their magic:
`BMD0` (model, `.nsbmd`), `BCA0` (joint animation, `.nsbca`), `BMA0`, `BTA0`,
`BTP0`, `BVA0` (material colour, texture SRT, texture pattern and visibility
animations; the signatures are the `NNS_G3D_SIGNATURE_NSB*` values in the
NitroSystem G3D headers). Other entries are written as `.bin`, for example the face
data in `Avatar/avaface.bin`, the icons in `sys/ava_icon/ava_icon.bin`, and the
last entry of every `chara/*.arc` (its format is not worked out yet).

| file(s) | read by |
|---|---|
| `chara/cd_XX.arc`, `cm_XX.arc`, `cs_XX.arc` | `Chara_Load` (character model and motions; the path table is at 0x020BA73C) |
| `AvaMotion/ab*.arc`, `ah*.arc` | `Avatar_LoadBodyMotion` / `Avatar_LoadHeadMotion` through the motion tables `Avatar_SelectBodyMotionTable` / `Avatar_SelectHeadMotionTable` pick |
| `Avatar/avabody.bin`, `avahead.bin` | `Avatar_LoadBody`, `Avatar_LoadHead` |
| `Avatar/avaitem.bin`, `avaother.bin` | `Avatar_LoadExtraPart` |
| `Avatar/avaface.bin` | `Chara_LoadFace` |
| `Effect/eff_data.bin` | `ModelVram_LoadEffEntryRaw` and the other `*Eff*` loaders |
| `map/map_data.bin` | `BoardMapObj_LoadMapDataEntry`, `Map08Fx3E_Init`, `Map08Fx41_Init` |
| `sys/ava_icon/ava_icon.bin` | `AvaIcon_LoadEntry` (ov00) |
| `sys/msg_win.bin` | `ModelVram_LoadModelEntry`, called by `Mode14Obj_PrintTalkMsg` and `BoardCmd_OpenTextBox` (ov00) |

## `dl/*.ca`

The `.ca` files are this layout compressed; see [ca.md](ca.md).

## Extractor

`make assets` (part `arc`) writes every entry to
`build/assets/arc/<file>/NNN.<ext>`, with the extension taken from the magic
(`.bin` otherwise). The manifest line lists the entry kinds and, for the pack
`.bin` files, the function that reads the file.
