# クッパ城 (Bowser's Castle)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | クッパ城 |
| English name | Bowser's Castle |
| Series | Super Mario |
| Map id | 2 |
| Map data | overlay 6, header at `0x0224fb7c` |
| Map select | slot 14 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 10: 決戦クッパ城！　いたスト王座決定戦](../tours/10_tour.md) stage 1, first clear |
| Districts | 8 |
| Squares | 57 |
| Default target | 20000 G |
| Starting cash | 1500 G |
| Salary | 300 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Map select text

ThemeParkSysMsg 36, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> Newスーパーマリオブラザーズに登場するクッパ城。マリオをくるしめた　ふくざつなこうぞうは「いたスト」でも　おなじ。ドアとぶんきのはんだん力が勝負をきめるマップだ。

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | クリボー | 5 |
| 1 | ノコノコ | 5 |
| 2 | メット | 4 |
| 3 | パタパタ | 4 |
| 4 | プクプク | 6 |
| 5 | ハンマーブロス | 6 |
| 6 | トゲゾー | 4 |
| 7 | ゲッソー | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード | 1 |
| 1 | ハート | 1 |
| 2 | ダイヤ | 1 |
| 3 | クローバー | 1 |
| 4 | 変わるマーク | 2 |
| 5 | ラッキー | 4 |
| 8 | 休日 | 2 |
| 9 | ぎんこう | 1 |
| 10 | カジノ | 1 |
| 11 | お店 | 31 |
| 12 | 空き地 | 7 |
| 20 | 扉 | 5 |

## Notes

- The board has a second set of square links, read on this map
  (`BoardMapObj_GetExitMask` keeps its link-set argument only for maps 2, 6,
  8 and 11; see [board format](../../docs/formats/board.md#link-table-12-bytes-per-square)).
- On this map a square of type 20 (扉) takes its exit mask from square 0's
  link entry (see the board format page).

## Tour mode

- [Tour 10: 決戦クッパ城！　いたスト王座決定戦](../tours/10_tour.md) stage 1 (target 25000 G)
