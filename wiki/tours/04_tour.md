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
| 1 | [マリオサーキット (Mario Circuit)](../boards/05_mario_circuit.md) | 12000 G | ２位以上 | [ルイージ (Luigi)](../characters/12_luigi.md), [スライム (Slime)](../characters/10_slime.md), [キャサリン (Birdo)](../characters/21_birdo.md) |
| 2 | [ピーチ城 (Peach's Castle)](../boards/06_peach_s_castle.md) | 15000 G | ２位以上 | [ルイージ (Luigi)](../characters/12_luigi.md), [プリン (Pudding)](../characters/01_pudding.md), [ワリオ (Wario)](../characters/17_wario.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- opponent [キャサリン (Birdo)](../characters/21_birdo.md): TourMsg 192 「フリープレイで　キャサリンが選択できるようになりました！」

Stage 2:

- opponent [ワリオ (Wario)](../characters/17_wario.md): TourMsg 194 「フリープレイで　ワリオが選択できるようになりました！」
- board [ピーチ城 (Peach's Castle)](../boards/06_peach_s_castle.md): TourMsg 205 「フリープレイで　ピーチ城が選択できるようになりました！」
- avatar part: TourMsg 221 「ヘイホーマスクを　入手しました！」
- avatar part: TourMsg 222 「ヘイホーの服を　入手しました！」
- once [Tour 3](03_tour.md) is also cleared: TourMsg 258 「メロメロ！　美人だらけのいたストツアーがプレイできるようになりました！」, TourMsg 259 「大天才！　ワリオ様のパワフルいただきツアーがプレイできるようになりました！」, TourMsg 264 「きせかえショップの　ラインナップがついかされました！」
