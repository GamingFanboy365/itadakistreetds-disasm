# Tour 2: ヨッシーの　ワクワクおさんぽツアー

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 1 |
| Name | ヨッシーの　ワクワクおさんぽツアー (TourMsg 268) |
| Stages | 1 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [ヨッシーアイランド (Yoshi's Island)](../boards/01_yoshi_s_island.md) | 15000 G | ３位以上 *(Top 3)* | [ヨッシー (Yoshi)](../characters/15_yoshi.md), [ヤンガス (Yangus)](../characters/05_yangus.md), [ルイージ (Luigi)](../characters/12_luigi.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- opponent [ルイージ (Luigi)](../characters/12_luigi.md): TourMsg 196 「フリープレイで　ルイージが選択できるようになりました！ *(Luigi can now be chosen in Free Play!)*」
- avatar part: TourMsg 217 「ヨッシーキャップを　入手しました！ *(You got a Yoshi Cap!)*」
- avatar part: TourMsg 218 「ヨッシースーツを　入手しました！ *(You got a Yoshi Suit!)*」
- TourMsg 256 「どきどき！　ホラーアドベンチャーツアーがプレイできるようになりました！ *(Thrills! Horror Adventure Tour can now be played!)*」, TourMsg 257 「にいさんとの思い出　キノコ王国一周ツアーがプレイできるようになりました！ *(Mushroom Kingdom Memories Tour can now be played!)*」
