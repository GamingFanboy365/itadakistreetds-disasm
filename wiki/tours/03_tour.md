# Tour 3: どきどき！　ホラーアドベンチャーツアー

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 2 |
| Name | どきどき！　ホラーアドベンチャーツアー (TourMsg 269) |
| Stages | 2 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [幽霊船 (Ghost Ship)](../boards/13_ghost_ship.md) | 12000 G | ２位以上 *(Top 2)* | [ももんじゃ (Platypunk)](../characters/09_platypunk.md), [ヤンガス (Yangus)](../characters/05_yangus.md), [ドンキーコング (Donkey Kong)](../characters/18_donkey_kong.md) |
| 2 | [魔神像 (Colossus)](../boards/10_colossus.md) | 15000 G | ２位以上 *(Top 2)* | [ももんじゃ (Platypunk)](../characters/09_platypunk.md), [クリフト (Kiryl)](../characters/03_kiryl.md), [アリーナ (Alena)](../characters/02_alena.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- opponent [ドンキーコング (Donkey Kong)](../characters/18_donkey_kong.md): TourMsg 191 「フリープレイで　ドンキーコングが選択できるようになりました！ *(Donkey Kong can now be chosen in Free Play!)*」

Stage 2:

- opponent [アリーナ (Alena)](../characters/02_alena.md): TourMsg 197 「フリープレイで　アリーナが選択できるようになりました！ *(Alena can now be chosen in Free Play!)*」
- board [魔神像 (Colossus)](../boards/10_colossus.md): TourMsg 207 「フリープレイで　魔神像が選択できるようになりました！ *(Colossus can now be chosen in Free Play!)*」
- avatar part: TourMsg 219 「あらくれマスクを　入手しました！ *(You got a Toughie Mask!)*」
- avatar part: TourMsg 220 「あらくれボディを　入手しました！ *(You got a Toughie Body!)*」
- once [Tour 4](04_tour.md) is also cleared: TourMsg 258 「メロメロ！　美人だらけのいたストツアーがプレイできるようになりました！ *(Smitten! The Beauties' Tour can now be played!)*」, TourMsg 259 「大天才！　ワリオ様のパワフルいただきツアーがプレイできるようになりました！ *(Genius! Great Wario's Power Tour can now be played!)*」, TourMsg 264 「きせかえショップの　ラインナップがついかされました！ *(The Dress-Up Shop has new items in stock!)*」
