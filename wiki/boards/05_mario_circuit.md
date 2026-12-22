# マリオサーキット (Mario Circuit)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | マリオサーキット *(Mario Circuit)* |
| English name | Mario Circuit |
| Series | Super Mario |
| Map id | 5 |
| Map data | overlay 9, header at `0x0224ecac` |
| Map select | slot 9 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | no tour stage (`0x021E548C` in overlay 2 has no entry for it) |
| Districts | 7 |
| Squares | 40 |
| Default target | 18000 G |
| Starting cash | 1800 G |
| Salary | 250 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Map select text

ThemeParkSysMsg 39, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> マリオカートシリーズに登場する　カート用のサーキットコース。わかれみちが多くコースのとりかたが運命を左右するサーキットさながらの勝負をたのしめる。
>
> *A kart circuit from the Mario Kart series. Your line through its many forks decides your fate.*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/05_mario_circuit.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | カーブ *(Curve)* | 4 |
| 1 | ストレート *(Straight)* | 4 |
| 2 | ピット *(Pit)* | 4 |
| 3 | スタンド *(Stands)* | 4 |
| 4 | バンク *(Banking)* | 4 |
| 5 | シケイン *(Chicane)* | 4 |
| 6 | ヘアピンカーブ *(Hairpin Turn)* | 4 |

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
| 11 | お店 *(Shop)* | 28 |
| 14 | ダイス *(Roll-on)* | 1 |

## Notes

- One of the two boards offered for Download Play ([Download Play](../download_play.md)).

## Tour mode

- [Tour 4: にいさんとの思い出　キノコ王国一周ツアー *(Mushroom Kingdom Memories Tour)*](../tours/04_tour.md) stage 1 (target 12000 G)
