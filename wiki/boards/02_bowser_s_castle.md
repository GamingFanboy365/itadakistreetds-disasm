# クッパ城 (Bowser's Castle)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | クッパ城 *(Bowser's Castle)* |
| English name | Bowser's Castle |
| Series | Super Mario |
| Map id | 2 |
| Map data | overlay 6, header at `0x0224fb7c` |
| Map select | slot 14 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 10: 決戦クッパ城！　いたスト王座決定戦 *(Bowser's Castle! Title Showdown)*](../tours/10_tour.md) stage 1, first clear |
| Districts | 8 |
| Squares | 57 |
| Default target | 20000 G |
| Starting cash | 1500 G |
| Salary | 300 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Map select text

ThemeParkSysMsg 36, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> Newスーパーマリオブラザーズに登場するクッパ城。マリオをくるしめた　ふくざつなこうぞうは「いたスト」でも　おなじ。ドアとぶんきのはんだん力が勝負をきめるマップだ。
>
> *Bowser's Castle from New Super Mario Bros. A tricky maze, where doors and forks decide the game.*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/02_bowser_s_castle.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | クリボー *(Goomba)* | 5 |
| 1 | ノコノコ *(Koopa Troopa)* | 5 |
| 2 | メット *(Buzzy Beetle)* | 4 |
| 3 | パタパタ *(Paratroopa)* | 4 |
| 4 | プクプク *(Cheep Cheep)* | 6 |
| 5 | ハンマーブロス *(Hammer Bro)* | 6 |
| 6 | トゲゾー *(Spiny)* | 4 |
| 7 | ゲッソー *(Blooper)* | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード *(Spade)* | 1 |
| 1 | ハート *(Heart)* | 1 |
| 2 | ダイヤ *(Diamond)* | 1 |
| 3 | クローバー *(Club)* | 1 |
| 4 | 変わるマーク *(Change-of-suit)* | 2 |
| 5 | ラッキー *(Boon)* | 4 |
| 8 | 休日 *(Take-a-break)* | 2 |
| 9 | ぎんこう *(Bank)* | 1 |
| 10 | カジノ *(Arcade)* | 1 |
| 11 | お店 *(Shop)* | 31 |
| 12 | 空き地 *(Vacant Plot)* | 7 |
| 20 | 扉 *(Door)* | 5 |

## Notes

- The board has a second set of square links, read on this map
  (`BoardMapObj_GetExitMask` keeps its link-set argument only for maps 2, 6,
  8 and 11; see [board format](../../docs/formats/board.md#link-table-12-bytes-per-square)).
- On this map a square of type 20 (扉 *(Door)*) takes its exit mask from square 0's
  link entry (see the board format page).

## Tour mode

- [Tour 10: 決戦クッパ城！　いたスト王座決定戦 *(Bowser's Castle! Title Showdown)*](../tours/10_tour.md) stage 1 (target 25000 G)
