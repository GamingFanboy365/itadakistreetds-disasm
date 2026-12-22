# スラバッカ島 (Slimenia)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | スラバッカ島 *(Slimenia)* |
| English name | Slimenia |
| Series | Dragon Quest |
| Map id | 12 |
| Map data | overlay 16, header at `0x0224eb0c` |
| Map select | slot 5 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 5: メロメロ！　美人だらけのいたストツアー *(Smitten! The Beauties' Tour)*](../tours/05_tour.md) stage 2, first clear |
| Districts | 9 |
| Squares | 61 |
| Default target | 20000 G |
| Starting cash | 2000 G |
| Salary | 300 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–7 |

## Map select text

ThemeParkSysMsg 33, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> スライムもりもりドラゴンクエストに登場する　まものたちがくらす島。ここでくらすスライムのかたちをしたマップでは　外周のほかまん中の目のところでもマークを集められる。
>
> *A monster island from Slime MoriMori DQ. Get suits on the slime's outer ring, and its eye too.*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/12_slimenia.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | スーランの町 *(Boingburg)* | 4 |
| 1 | カラカラ水源 *(Karakara Spring)* | 4 |
| 2 | しっぽ団 *(Plob)* | 4 |
| 3 | スーランビーチ *(Boingburg Beach)* | 4 |
| 4 | ノッケの森 *(Nokke Woods)* | 4 |
| 5 | ニコミスキ鉱山 *(Nikomisky Mine)* | 4 |
| 6 | メラゾマ火山 *(Mt. Merazoma)* | 4 |
| 7 | ミオ・ロシタル *(Mio Roshtal)* | 4 |
| 8 | ウルオッター川 *(Ul Otter River)* | 5 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード *(Spade)* | 2 |
| 1 | ハート *(Heart)* | 2 |
| 2 | ダイヤ *(Diamond)* | 2 |
| 3 | クローバー *(Club)* | 2 |
| 5 | ラッキー *(Boon)* | 1 |
| 6 | 超ラッキー *(Boom)* | 1 |
| 7 | チャンスカード *(Venture)* | 2 |
| 8 | 休日 *(Take-a-break)* | 1 |
| 9 | ぎんこう *(Bank)* | 1 |
| 10 | カジノ *(Arcade)* | 1 |
| 11 | お店 *(Shop)* | 36 |
| 12 | 空き地 *(Vacant Plot)* | 1 |
| 13 | 株屋 *(Stockbroker)* | 2 |
| 14 | ダイス *(Roll-on)* | 2 |
| 15 | 旅の扉 *(Backstreet)* | 4 |
| 19 | 大砲 *(Cannon)* | 1 |

## Tour mode

- [Tour 5: メロメロ！　美人だらけのいたストツアー *(Smitten! The Beauties' Tour)*](../tours/05_tour.md) stage 2 (target 20000 G)
