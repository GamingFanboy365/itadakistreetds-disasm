# ピーチ城 (Peach's Castle)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | ピーチ城 |
| English name | Peach's Castle |
| Series | Super Mario |
| Map id | 6 |
| Map data | overlay 10, header at `0x0224ec10` |
| Map select | slot 10 of 14 (table `0x0223524A` in overlay 1) |
| Districts | 8 |
| Squares | 59 |
| Default target | 20000 G |
| Starting cash | 2000 G |
| Salary | 300 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | ピーチのへや | 4 |
| 1 | かいぎしつ | 4 |
| 2 | エントランス | 4 |
| 3 | えっけんの間 | 4 |
| 4 | しつむしつ | 4 |
| 5 | ぎょくざ | 4 |
| 6 | ピーチガーデン | 6 |
| 7 | じょうもん | 6 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード | 2 |
| 1 | ハート | 2 |
| 2 | ダイヤ | 2 |
| 3 | クローバー | 2 |
| 6 | 超ラッキー | 1 |
| 7 | チャンスカード | 1 |
| 8 | 休日 | 2 |
| 9 | ぎんこう | 1 |
| 10 | カジノ | 1 |
| 11 | お店 | 34 |
| 12 | 空き地 | 2 |
| 14 | ダイス | 1 |
| 15 | 土管 | 4 |
| 17 | 変形スイッチ | 4 |

## Notes

- The board has a second set of square links, which the code switches to
  (`BoardMapObj_GetExitMask` keeps its link-set argument only for maps 2, 6,
  8 and 11; see [board format](../../docs/formats/board.md#link-table-12-bytes-per-square)).

## Tour mode

- [Tour 4: にいさんとの思い出　キノコ王国一周ツアー](../tours/04_tour.md) stage 2 (target 15000 G)
