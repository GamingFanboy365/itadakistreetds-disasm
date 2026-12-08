# Overlay 19 map (no name)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | (empty) |
| Map id | none (see below) |
| Map data | overlay 19, header at `0x0224e7a4` |
| Map select | not in the map select table (`0x0223524A` in overlay 1) |
| Districts | 6 |
| Squares | 34 |
| Default target | 20000 G |
| Starting cash | 2000 G |
| Salary | 500 G + 100 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | Area01 | count 6, every entry 0xFF |
| 1 | Area02 | count 6, every entry 0xFF |
| 2 | Area03 | count 6, every entry 0xFF |
| 3 | Area04 | count 6, every entry 0xFF |
| 4 | Area05 | count 6, every entry 0xFF |
| 5 | Area06 | count 4, every entry 0xFF |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 12 | 空き地 *(Vacant Plot)* | 34 |

## Notes

- The header's id is 0x7F and its name is an empty string. Its districts are
  named `Area01`–`Area06` and list no squares (their count bytes are 6 or 4, every slot 0xFF); all 34 squares are type 12
  (空き地 *(Vacant Plot)*), and none has a neighbour.
- The only reader found is `MapPreview_BuildOverlay1B`, which draws a map
  preview from this header (`MapSelect_RestoreSubScreen` calls it). See
  [board format](../../docs/formats/board.md).
