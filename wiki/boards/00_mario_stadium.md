# マリオスタジアム (Mario Stadium)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | マリオスタジアム *(Mario Stadium)* |
| English name | Mario Stadium |
| Series | Super Mario |
| Map id | 0 |
| Map data | overlay 4, header at `0x0224f318` |
| Map select | slot 11 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 6: 大天才！　ワリオ様のパワフルいただきツアー *(Genius! Great Wario's Power Tour)*](../tours/06_tour.md) stage 1, first clear |
| Districts | 6 |
| Squares | 38 |
| Default target | 13000 G |
| Starting cash | 1500 G |
| Salary | 250 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–7 |

## Map select text

ThemeParkSysMsg 35, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> スーパーマリオスタジアムに登場するビーチサイドにある球場。マップも　グランドをモチーフにしておりマークを集めたらぎんこうへホームイン。得点ならぬ賞金ゲット！
>
> *A beachside ballpark from Mario Superstar Baseball. Get suits, then run home to the bank!*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/00_mario_stadium.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | キャッチャー *(Catcher)* | 4 |
| 1 | サード *(Third Base)* | 4 |
| 2 | ファースト *(First Base)* | 4 |
| 3 | レフト *(Left Field)* | 4 |
| 4 | センター *(Center Field)* | 4 |
| 5 | ライト *(Right Field)* | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード *(Spade)* | 1 |
| 1 | ハート *(Heart)* | 1 |
| 2 | ダイヤ *(Diamond)* | 1 |
| 3 | クローバー *(Club)* | 1 |
| 5 | ラッキー *(Boon)* | 1 |
| 7 | チャンスカード *(Venture)* | 3 |
| 8 | 休日 *(Take-a-break)* | 1 |
| 9 | ぎんこう *(Bank)* | 1 |
| 10 | カジノ *(Arcade)* | 1 |
| 11 | お店 *(Shop)* | 24 |
| 13 | 株屋 *(Stockbroker)* | 1 |
| 14 | ダイス *(Roll-on)* | 2 |

## Notes


## Tour mode

- [Tour 6: 大天才！　ワリオ様のパワフルいただきツアー *(Genius! Great Wario's Power Tour)*](../tours/06_tour.md) stage 1 (target 15000 G)
