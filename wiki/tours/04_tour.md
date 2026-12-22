# Tour 4: にいさんとの思い出　キノコ王国一周ツアー

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 3 |
| Name | にいさんとの思い出　キノコ王国一周ツアー (TourMsg 270) |
| Stages | 2 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [マリオサーキット (Mario Circuit)](../boards/05_mario_circuit.md) | 12000 G | ２位以上 *(Top 2)* | [ルイージ (Luigi)](../characters/12_luigi.md), [スライム (Slime)](../characters/10_slime.md), [キャサリン (Birdo)](../characters/21_birdo.md) |
| 2 | [ピーチ城 (Peach's Castle)](../boards/06_peach_s_castle.md) | 15000 G | ２位以上 *(Top 2)* | [ルイージ (Luigi)](../characters/12_luigi.md), [プリン (Princessa)](../characters/01_pudding.md), [ワリオ (Wario)](../characters/17_wario.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- opponent [キャサリン (Birdo)](../characters/21_birdo.md): TourMsg 192 「フリープレイで　キャサリンが選択できるようになりました！ *(Birdo can now be chosen in Free Play!)*」

Stage 2:

- opponent [ワリオ (Wario)](../characters/17_wario.md): TourMsg 194 「フリープレイで　ワリオが選択できるようになりました！ *(Wario can now be chosen in Free Play!)*」
- board [ピーチ城 (Peach's Castle)](../boards/06_peach_s_castle.md): TourMsg 205 「フリープレイで　ピーチ城が選択できるようになりました！ *(Peach's Castle can now be chosen in Free Play!)*」
- avatar part: TourMsg 221 「ヘイホーマスクを　入手しました！ *(You got a Shy Guy Mask!)*」
- avatar part: TourMsg 222 「ヘイホーの服を　入手しました！ *(You got a Shy Guy Outfit!)*」
- once [Tour 3](03_tour.md) is also cleared: TourMsg 258 「メロメロ！　美人だらけのいたストツアーがプレイできるようになりました！ *(Smitten! The Beauties' Tour can now be played!)*」, TourMsg 259 「大天才！　ワリオ様のパワフルいただきツアーがプレイできるようになりました！ *(Genius! Great Wario's Power Tour can now be played!)*」, TourMsg 264 「きせかえショップの　ラインナップがついかされました！ *(The Dress-Up Shop has new items in stock!)*」
