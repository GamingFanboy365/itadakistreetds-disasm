# トロデーン城 (Castle Trodain)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | トロデーン城 *(Castle Trodain)* |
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
>
> *A lovely, peaceful castle from DQ VIII. Its simple but deep route makes for a quick game.*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/07_castle_trodain.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | トラペッタ *(Farebury)* | 4 |
| 1 | リーザス *(Alexandria)* | 4 |
| 2 | ポルトリンク *(Port Prospect)* | 4 |
| 3 | パルミド *(Pickham)* | 4 |
| 4 | アスカンタ *(Ascantha)* | 4 |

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
| 11 | お店 *(Shop)* | 20 |

## Notes

- One of the two boards offered for Download Play ([Download Play](../download_play.md)).

## Tour mode

- [Tour 1: トロデーンで　遊んでーんツアー *(The Trodain Playtime Tour)*](../tours/01_tour.md) stage 1 (target 12000 G)
- [Tour 7: いっしょに　たんけん！　お宝はっくつツアー *(Let's Explore! Treasure Hunt Tour)*](../tours/07_tour.md) stage 1 (target 17000 G)
