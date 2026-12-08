# Tour 7: いっしょに　たんけん！　お宝はっくつツアー

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 6 |
| Name | いっしょに　たんけん！　お宝はっくつツアー (TourMsg 273) |
| Stages | 2 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [トロデーン城 (Castle Trodain)](../boards/07_castle_trodain.md) | 17000 G | 優勝 | [ビアンカ (Bianca)](../characters/04_bianca.md), [デイジー (Daisy)](../characters/14_daisy.md), [ハッサン (Hassan)](../characters/08_hassan.md) |
| 2 | [カンダタ遺跡 (Robbin' Hood Ruins)](../boards/11_robbin_hood_ruins.md) | 22000 G | 優勝 | [ビアンカ (Bianca)](../characters/04_bianca.md), [ヨッシー (Yoshi)](../characters/15_yoshi.md), [ククール (Angelo)](../characters/07_angelo.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- nothing

Stage 2:

- opponent [ククール (Angelo)](../characters/07_angelo.md): TourMsg 201 「フリープレイで　ククールが選択できるようになりました！」
- board [カンダタ遺跡 (Robbin' Hood Ruins)](../boards/11_robbin_hood_ruins.md): TourMsg 211 「フリープレイで　カンダタ遺跡が選択できるようになりました！」
- avatar part: TourMsg 227 「モリーヘアを　入手しました！」
- avatar part: TourMsg 228 「モリーの服を　入手しました！」
- once [Tour 8](08_tour.md) is also cleared: TourMsg 262 「いざ伝説の地へ…　ロトの勇者たいけんツアーがプレイできるようになりました！」, TourMsg 264 「きせかえショップの　ラインナップがついかされました！」
