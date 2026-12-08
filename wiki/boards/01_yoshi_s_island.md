# ヨッシーアイランド (Yoshi's Island)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | ヨッシーアイランド |
| English name | Yoshi's Island |
| Series | Super Mario |
| Map id | 1 |
| Map data | overlay 5, header at `0x0224ee14` |
| Map select | slot 8 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | no tour stage (`0x021E548C` in overlay 2 has no entry for it) |
| Districts | 6 |
| Squares | 34 |
| Default target | 12000 G |
| Starting cash | 1200 G |
| Salary | 300 G + 100 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Map select text

ThemeParkSysMsg 34, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> ヨッシーアイランドに登場する島で　いろんなヨッシーたちがすむ。マリオも赤ちゃんのころ大ぼうけんをした。左と右　どちら回りで進むかが　勝負の分かれ目になるか！？

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | あかヨッシー | 4 |
| 1 | みず色ヨッシー | 4 |
| 2 | きいろヨッシー | 4 |
| 3 | みどりヨッシー | 4 |
| 4 | あおヨッシー | 4 |
| 5 | ピンクヨッシー | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード | 1 |
| 1 | ハート | 1 |
| 2 | ダイヤ | 1 |
| 3 | クローバー | 1 |
| 5 | ラッキー | 1 |
| 7 | チャンスカード | 1 |
| 8 | 休日 | 1 |
| 9 | ぎんこう | 1 |
| 10 | カジノ | 1 |
| 11 | お店 | 24 |
| 14 | ダイス | 1 |

## Tour mode

- [Tour 2: ヨッシーの　ワクワクおさんぽツアー](../tours/02_tour.md) stage 1 (target 15000 G)
- [Tour 8: ふたたびぼうけんへ！　伝説のヒーローツアー](../tours/08_tour.md) stage 1 (target 18000 G)
