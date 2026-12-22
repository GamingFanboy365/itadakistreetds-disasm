# アレフガルド (Alefgard)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | アレフガルド *(Alefgard)* |
| English name | Alefgard |
| Series | Dragon Quest |
| Map id | 9 |
| Map data | overlay 13, header at `0x0224ed68` |
| Map select | slot 7 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 9: いざ伝説の地へ…　ロトの勇者たいけんツアー *(To Legend's Land! Erdrick Tour)*](../tours/09_tour.md) stage 1, first clear |
| Districts | 11 |
| Squares | 75 |
| Default target | 20000 G |
| Starting cash | 1800 G |
| Salary | 300 G + 200 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–7 |

## Map select text

ThemeParkSysMsg 29, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> ドラゴンクエストに登場するたいりく。勇者ロトの伝説はここからはじまった。マップの大きさとエリア数は最大クラス！そうだいな　ぶたいでぞんぶんに　戦おう。
>
> *The land of DQ where Erdrick's legend began. One of the biggest boards, with the most districts!*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/09_alefgard.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | 沼地の洞くつ *(Quagmire Cave)* | 4 |
| 1 | マイラの村 *(Kol)* | 4 |
| 2 | 聖なるほこら *(Sanctum)* | 4 |
| 3 | あめのほこら *(Shrine of Rain)* | 4 |
| 4 | リムルダール *(Rimuldar)* | 4 |
| 5 | ラダトーム *(Tantegel)* | 4 |
| 6 | りゅうおうの城 *(Charlock Castle)* | 4 |
| 7 | ガライ *(Galenholm)* | 4 |
| 8 | ロトの洞くつ *(Erdrick's Hollow)* | 4 |
| 9 | ドムドーラ *(Damdara)* | 4 |
| 10 | メルキド *(Cantlin)* | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード *(Spade)* | 3 |
| 1 | ハート *(Heart)* | 3 |
| 2 | ダイヤ *(Diamond)* | 3 |
| 3 | クローバー *(Club)* | 3 |
| 5 | ラッキー *(Boon)* | 1 |
| 6 | 超ラッキー *(Boom)* | 1 |
| 7 | チャンスカード *(Venture)* | 4 |
| 8 | 休日 *(Take-a-break)* | 2 |
| 9 | ぎんこう *(Bank)* | 1 |
| 10 | カジノ *(Arcade)* | 1 |
| 11 | お店 *(Shop)* | 40 |
| 12 | 空き地 *(Vacant Plot)* | 4 |
| 14 | ダイス *(Roll-on)* | 1 |
| 15 | 旅の扉 *(Backstreet)* | 6 |
| 19 | 大砲 *(Cannon)* | 2 |

## Tour mode

- [Tour 9: いざ伝説の地へ…　ロトの勇者たいけんツアー *(To Legend's Land! Erdrick Tour)*](../tours/09_tour.md) stage 1 (target 25000 G)
