# 幽霊船 (Ghost Ship)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | 幽霊船 *(Ghost Ship)* |
| English name | Ghost Ship |
| Series | Dragon Quest |
| Map id | 13 |
| Map data | overlay 17, header at `0x0224edd4` |
| Map select | slot 2 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | no tour stage (`0x021E548C` in overlay 2 has no entry for it) |
| Districts | 6 |
| Squares | 34 |
| Default target | 13000 G |
| Starting cash | 1300 G |
| Salary | 250 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–7 |

## Map select text

ThemeParkSysMsg 30, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> ドラゴンクエストⅢに登場する船。かつてはふなのりが　のっておりあらしでしずんだ今もひっそり　大うなばらをさまよっている。マップはちいさめだがルート選びが　重要だ。
>
> *A ship from DQ III, sunk in a storm, still drifting the sea. A small board, but your route matters.*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/13_ghost_ship.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | フィギアヘッド *(Figurehead)* | 4 |
| 1 | デッキ *(Deck)* | 4 |
| 2 | マスト *(Mast)* | 4 |
| 3 | セイル *(Sail)* | 4 |
| 4 | 船長しつ *(Captain's Cabin)* | 4 |
| 5 | そうだしつ *(Wheelhouse)* | 4 |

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

- [Tour 3: どきどき！　ホラーアドベンチャーツアー *(Thrills! Horror Adventure Tour)*](../tours/03_tour.md) stage 1 (target 12000 G)
