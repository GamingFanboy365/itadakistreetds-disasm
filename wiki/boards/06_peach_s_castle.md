# ピーチ城 (Peach's Castle)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | ピーチ城 *(Peach's Castle)* |
| English name | Peach's Castle |
| Series | Super Mario |
| Map id | 6 |
| Map data | overlay 10, header at `0x0224ec10` |
| Map select | slot 10 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 4: にいさんとの思い出　キノコ王国一周ツアー *(Mushroom Kingdom Memories Tour)*](../tours/04_tour.md) stage 2, first clear |
| Districts | 8 |
| Squares | 59 |
| Default target | 20000 G |
| Starting cash | 2000 G |
| Salary | 300 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Map select text

ThemeParkSysMsg 40, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> ピーチ姫がすむキノコ王国のお城。スーパーマリオ64などに登場。ドカンがはりめぐらされ　マスはスイッチでくっついたりはなれたりするトリッキーなマップだ。
>
> *Peach's Castle, from Super Mario 64 and more. Warp Pipes and switches join and split squares.*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/06_peach_s_castle.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | ピーチのへや *(Peach's Room)* | 4 |
| 1 | かいぎしつ *(Council Room)* | 4 |
| 2 | エントランス *(Entrance Hall)* | 4 |
| 3 | えっけんの間 *(Audience Hall)* | 4 |
| 4 | しつむしつ *(Office)* | 4 |
| 5 | ぎょくざ *(Throne Room)* | 4 |
| 6 | ピーチガーデン *(Peach Gardens)* | 6 |
| 7 | じょうもん *(Main Gate)* | 6 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード *(Spade)* | 2 |
| 1 | ハート *(Heart)* | 2 |
| 2 | ダイヤ *(Diamond)* | 2 |
| 3 | クローバー *(Club)* | 2 |
| 6 | 超ラッキー *(Boom)* | 1 |
| 7 | チャンスカード *(Venture)* | 1 |
| 8 | 休日 *(Take-a-break)* | 2 |
| 9 | ぎんこう *(Bank)* | 1 |
| 10 | カジノ *(Arcade)* | 1 |
| 11 | お店 *(Shop)* | 34 |
| 12 | 空き地 *(Vacant Plot)* | 2 |
| 14 | ダイス *(Roll-on)* | 1 |
| 15 | 土管 *(Warp Pipe)* | 4 |
| 17 | 変形スイッチ *(Switch)* | 4 |

## Notes

- The board has a second set of square links, which the code switches to
  (`BoardMapObj_GetExitMask` keeps its link-set argument only for maps 2, 6,
  8 and 11; see [board format](../../docs/formats/board.md#link-table-12-bytes-per-square)).

## Tour mode

- [Tour 4: にいさんとの思い出　キノコ王国一周ツアー *(Mushroom Kingdom Memories Tour)*](../tours/04_tour.md) stage 2 (target 15000 G)
