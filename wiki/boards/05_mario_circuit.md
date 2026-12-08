# マリオサーキット (Mario Circuit)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | マリオサーキット |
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

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | カーブ | 4 |
| 1 | ストレート | 4 |
| 2 | ピット | 4 |
| 3 | スタンド | 4 |
| 4 | バンク | 4 |
| 5 | シケイン | 4 |
| 6 | ヘアピンカーブ | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード | 1 |
| 1 | ハート | 1 |
| 2 | ダイヤ | 1 |
| 3 | クローバー | 1 |
| 5 | ラッキー | 1 |
| 7 | チャンスカード | 3 |
| 8 | 休日 | 1 |
| 9 | ぎんこう | 1 |
| 10 | カジノ | 1 |
| 11 | お店 | 28 |
| 14 | ダイス | 1 |

## Notes

- One of the two boards offered for Download Play ([Download Play](../download_play.md)).

## Tour mode

- [Tour 4: にいさんとの思い出　キノコ王国一周ツアー](../tours/04_tour.md) stage 1 (target 12000 G)
