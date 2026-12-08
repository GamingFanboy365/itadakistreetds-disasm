# Tour 5: メロメロ！　美人だらけのいたストツアー

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 4 |
| Name | メロメロ！　美人だらけのいたストツアー (TourMsg 271) |
| Stages | 2 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [死の火山 (Mt. Magmageddon)](../boards/08_mt_magmageddon.md) | 15000 G | ２位以上 | [アリーナ (Alena)](../characters/02_alena.md), [キャサリン (Birdo)](../characters/21_birdo.md), [デイジー (Daisy)](../characters/14_daisy.md) |
| 2 | [スラバッカ島 (Slimenia)](../boards/12_slimenia.md) | 20000 G | 優勝 | [アリーナ (Alena)](../characters/02_alena.md), [プリン (Pudding)](../characters/01_pudding.md), [ビアンカ (Bianca)](../characters/04_bianca.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- opponent [デイジー (Daisy)](../characters/14_daisy.md): TourMsg 199 「フリープレイで　デイジーが選択できるようになりました！」
- board [死の火山 (Mt. Magmageddon)](../boards/08_mt_magmageddon.md): TourMsg 210 「フリープレイで　死の火山が選択できるようになりました！」

Stage 2:

- opponent [ビアンカ (Bianca)](../characters/04_bianca.md): TourMsg 200 「フリープレイで　ビアンカが選択できるようになりました！」
- board [スラバッカ島 (Slimenia)](../boards/12_slimenia.md): TourMsg 208 「フリープレイで　スラバッカ島が選択できるようになりました！」
- avatar part: TourMsg 223 「うさみみバンドを　入手しました！」
- avatar part: TourMsg 224 「バニースーツを　入手しました！」
- once [Tour 6](06_tour.md) is also cleared: TourMsg 260 「いっしょに　たんけん！　お宝はっくつツアーがプレイできるようになりました！」, TourMsg 261 「ふたたびぼうけんへ！　伝説のヒーローツアーがプレイできるようになりました！」, TourMsg 265 「ルール設定に　空き地モードがついかされました！」
