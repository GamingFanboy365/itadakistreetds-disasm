# Tour 6: 大天才！　ワリオ様のパワフルいただきツアー

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 5 |
| Name | 大天才！　ワリオ様のパワフルいただきツアー (TourMsg 272) |
| Stages | 2 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [マリオスタジアム (Mario Stadium)](../boards/00_mario_stadium.md) | 15000 G | ２位以上 *(Top 2)* | [ワリオ (Wario)](../characters/17_wario.md), [ドンキーコング (Donkey Kong)](../characters/18_donkey_kong.md), [ハッサン (Hassan)](../characters/08_hassan.md) |
| 2 | [ドルピックタウン (Delfino Plaza)](../boards/04_delfino_plaza.md) | 20000 G | 優勝 *(1st)* | [ワリオ (Wario)](../characters/17_wario.md), [ヨッシー (Yoshi)](../characters/15_yoshi.md), [ワルイージ (Waluigi)](../characters/19_waluigi.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- opponent [ハッサン (Hassan)](../characters/08_hassan.md): TourMsg 195 「フリープレイで　ハッサンが選択できるようになりました！ *(Carver can now be chosen in Free Play!)*」
- board [マリオスタジアム (Mario Stadium)](../boards/00_mario_stadium.md): TourMsg 206 「フリープレイで　マリオスタジアムが選択できるようになりました！ *(Mario Stadium can now be chosen in Free Play!)*」

Stage 2:

- opponent [ワルイージ (Waluigi)](../characters/19_waluigi.md): TourMsg 198 「フリープレイで　ワルイージが選択できるようになりました！ *(Waluigi can now be chosen in Free Play!)*」
- board [ドルピックタウン (Delfino Plaza)](../boards/04_delfino_plaza.md): TourMsg 209 「フリープレイで　ドルピックタウンが選択できるようになりました！ *(Delfino Plaza can now be chosen in Free Play!)*」
- avatar part: TourMsg 225 「ほうだいヘッドを　入手しました！ *(You got a Bill Blaster Head!)*」
- avatar part: TourMsg 226 「キラースーツを　入手しました！ *(You got a Bullet Bill Suit!)*」
- once [Tour 5](05_tour.md) is also cleared: TourMsg 260 「いっしょに　たんけん！　お宝はっくつツアーがプレイできるようになりました！ *(Let's Explore! Treasure Hunt Tour can now be played!)*」, TourMsg 261 「ふたたびぼうけんへ！　伝説のヒーローツアーがプレイできるようになりました！ *(Off Again! Legendary Hero Tour can now be played!)*」, TourMsg 265 「ルール設定に　空き地モードがついかされました！ *(A vacant plot mode has been added to the rule settings!)*」
