# ヨッシーアイランド (Yoshi's Island)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | ヨッシーアイランド *(Yoshi's Island)* |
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
>
> *Yoshi's Island, home of all sorts of Yoshis. Going left or right may decide the game!*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/01_yoshi_s_island.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | あかヨッシー *(Red Yoshi)* | 4 |
| 1 | みず色ヨッシー *(Light-Blue Yoshi)* | 4 |
| 2 | きいろヨッシー *(Yellow Yoshi)* | 4 |
| 3 | みどりヨッシー *(Green Yoshi)* | 4 |
| 4 | あおヨッシー *(Blue Yoshi)* | 4 |
| 5 | ピンクヨッシー *(Pink Yoshi)* | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード *(Spade)* | 1 |
| 1 | ハート *(Heart)* | 1 |
| 2 | ダイヤ *(Diamond)* | 1 |
| 3 | クローバー *(Club)* | 1 |
| 5 | ラッキー *(Boon)* | 1 |
| 7 | チャンスカード *(Venture)* | 1 |
| 8 | 休日 *(Take-a-break)* | 1 |
| 9 | ぎんこう *(Bank)* | 1 |
| 10 | カジノ *(Arcade)* | 1 |
| 11 | お店 *(Shop)* | 24 |
| 14 | ダイス *(Roll-on)* | 1 |

## Tour mode

- [Tour 2: ヨッシーの　ワクワクおさんぽツアー *(Yoshi's Exciting Stroll Tour)*](../tours/02_tour.md) stage 1 (target 15000 G)
- [Tour 8: ふたたびぼうけんへ！　伝説のヒーローツアー *(Off Again! Legendary Hero Tour)*](../tours/08_tour.md) stage 1 (target 18000 G)
