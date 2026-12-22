# スーパーマリオブラザーズ (Super Mario Bros.)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | スーパーマリオブラザーズ *(Super Mario Bros.)* |
| English name | Super Mario Bros. |
| Series | Super Mario |
| Map id | 3 |
| Map data | overlay 7, header at `0x0224ea88` |
| Map select | slot 13 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 8: ふたたびぼうけんへ！　伝説のヒーローツアー *(Off Again! Legendary Hero Tour)*](../tours/08_tour.md) stage 2, first clear |
| Districts | 9 |
| Squares | 48 |
| Default target | 18000 G |
| Starting cash | 1800 G |
| Salary | 250 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–7 |

## Map select text

ThemeParkSysMsg 37, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> 初代スーパーマリオブラザーズから登場。ノコノコやクリボーなどおなじみのかおがうろついている。きょだいな「M」がたのマップはシンプルなのでまっこう勝負になるぞ。
>
> *From Super Mario Bros., with Koopas and Goombas about. A big M-shaped board: a head-on fight!*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/03_super_mario_bros.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | ＷＯＲＬＤ１ | 4 |
| 1 | ＷＯＲＬＤ２ | 4 |
| 2 | ＷＯＲＬＤ３ | 4 |
| 3 | ＷＯＲＬＤ４ | 4 |
| 4 | ＷＯＲＬＤ５ | 4 |
| 5 | ＷＯＲＬＤ６ | 4 |
| 6 | ＷＯＲＬＤ７ | 4 |
| 7 | ＷＯＲＬＤ８ | 4 |
| 8 | ＷＯＲＬＤ９ | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード *(Spade)* | 1 |
| 1 | ハート *(Heart)* | 1 |
| 2 | ダイヤ *(Diamond)* | 1 |
| 3 | クローバー *(Club)* | 1 |
| 5 | ラッキー *(Boon)* | 1 |
| 6 | 超ラッキー *(Boom)* | 1 |
| 7 | チャンスカード *(Venture)* | 2 |
| 8 | 休日 *(Take-a-break)* | 1 |
| 9 | ぎんこう *(Bank)* | 1 |
| 10 | カジノ *(Arcade)* | 1 |
| 11 | お店 *(Shop)* | 36 |
| 14 | ダイス *(Roll-on)* | 1 |

## Tour mode

- [Tour 8: ふたたびぼうけんへ！　伝説のヒーローツアー *(Off Again! Legendary Hero Tour)*](../tours/08_tour.md) stage 2 (target 22000 G)
