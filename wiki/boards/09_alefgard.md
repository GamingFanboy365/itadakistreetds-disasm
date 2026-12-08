# アレフガルド (Alefgard)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | アレフガルド |
| English name | Alefgard |
| Series | Dragon Quest |
| Map id | 9 |
| Map data | overlay 13, header at `0x0224ed68` |
| Map select | slot 7 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 9: いざ伝説の地へ…　ロトの勇者たいけんツアー](../tours/09_tour.md) stage 1, first clear |
| Districts | 11 |
| Squares | 75 |
| Default target | 20000 G |
| Starting cash | 1800 G |
| Salary | 300 G + 200 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–7 |

## Map select text

ThemeParkSysMsg 29, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> ドラゴンクエストに登場するたいりく。勇者ロトの伝説はここからはじまった。マップの大きさとエリア数は最大クラス！そうだいな　ぶたいでぞんぶんに　戦おう。

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | 沼地の洞くつ | 4 |
| 1 | マイラの村 | 4 |
| 2 | 聖なるほこら | 4 |
| 3 | あめのほこら | 4 |
| 4 | リムルダール | 4 |
| 5 | ラダトーム | 4 |
| 6 | りゅうおうの城 | 4 |
| 7 | ガライ | 4 |
| 8 | ロトの洞くつ | 4 |
| 9 | ドムドーラ | 4 |
| 10 | メルキド | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード | 3 |
| 1 | ハート | 3 |
| 2 | ダイヤ | 3 |
| 3 | クローバー | 3 |
| 5 | ラッキー | 1 |
| 6 | 超ラッキー | 1 |
| 7 | チャンスカード | 4 |
| 8 | 休日 | 2 |
| 9 | ぎんこう | 1 |
| 10 | カジノ | 1 |
| 11 | お店 | 40 |
| 12 | 空き地 | 4 |
| 14 | ダイス | 1 |
| 15 | 旅の扉 | 6 |
| 19 | 大砲 | 2 |

## Tour mode

- [Tour 9: いざ伝説の地へ…　ロトの勇者たいけんツアー](../tours/09_tour.md) stage 1 (target 25000 G)
