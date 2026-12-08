# カンダタ遺跡 (Robbin' Hood Ruins)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | カンダタ遺跡 |
| English name | Robbin' Hood Ruins |
| Series | Dragon Quest |
| Map id | 11 |
| Map data | overlay 15, header at `0x0224f7f0` |
| Map select | slot 6 of 14 (table `0x0223524A` in overlay 1) |
| Districts | 7 |
| Squares | 49 |
| Default target | 16000 G |
| Starting cash | 1600 G |
| Salary | 300 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | 小さなメダル | 4 |
| 1 | ドラゴンキラー | 4 |
| 2 | くさったパン | 4 |
| 3 | 大きなパン | 4 |
| 4 | チーズシールド | 4 |
| 5 | トンネルの杖 | 4 |
| 6 | そうこのつぼ | 6 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード | 2 |
| 1 | ハート | 2 |
| 2 | ダイヤ | 2 |
| 3 | クローバー | 2 |
| 7 | チャンスカード | 1 |
| 8 | 休日 | 1 |
| 9 | ぎんこう | 1 |
| 11 | お店 | 28 |
| 12 | 空き地 | 2 |
| 14 | ダイス | 1 |
| 15 | 旅の扉 | 2 |
| 17 | 変形スイッチ | 3 |
| 19 | 大砲 | 2 |

## Notes

- The board has a second set of square links, which the code switches to
  (`BoardMapObj_GetExitMask` keeps its link-set argument only for maps 2, 6,
  8 and 11; see [board format](../../docs/formats/board.md#link-table-12-bytes-per-square)).

## Tour mode

- [Tour 7: いっしょに　たんけん！　お宝はっくつツアー](../tours/07_tour.md) stage 2 (target 22000 G)
