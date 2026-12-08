# トロデーン城 (Castle Trodain)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | トロデーン城 |
| English name | Castle Trodain |
| Series | Dragon Quest |
| Map id | 7 |
| Map data | overlay 11, header at `0x0224e9ac` |
| Map select | slot 1 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | no tour stage (`0x021E548C` in overlay 2 has no entry for it) |
| Districts | 5 |
| Squares | 29 |
| Default target | 10000 G |
| Starting cash | 1200 G |
| Salary | 300 G + 100 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Map select text

ThemeParkSysMsg 27, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> ドラゴンクエストⅧに登場する　うつくしくへいわなお城。ルートはたんじゅんだがおくがふかく　短時間で「いたスト」の面白さをたいけんできるぞ。

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | トラペッタ | 4 |
| 1 | リーザス | 4 |
| 2 | ポルトリンク | 4 |
| 3 | パルミド | 4 |
| 4 | アスカンタ | 4 |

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
| 11 | お店 | 20 |

## Notes

- One of the two boards offered for Download Play ([Download Play](../download_play.md)).

## Tour mode

- [Tour 1: トロデーンで　遊んでーんツアー](../tours/01_tour.md) stage 1 (target 12000 G)
- [Tour 7: いっしょに　たんけん！　お宝はっくつツアー](../tours/07_tour.md) stage 1 (target 17000 G)
