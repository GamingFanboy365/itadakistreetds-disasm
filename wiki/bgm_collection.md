# The BGM collection

[Wiki index](README.md)

The BGM collection is a sound test with 32 tracks. Clearing [Tour 10](tours/10_tour.md) adds it to the collection menu. It shows no track titles, only the game each piece comes from, so that is what the table lists.

| No. | From | Sequence |
|---|---|---|
| 01 | ドラゴンクエスト *(Dragon Quest)* | 39 (0x27) |
| 02 | ドラゴンクエスト *(Dragon Quest)* | 53 (0x35) |
| 03 | ドラゴンクエストⅢ ～そして伝説へ～ *(Dragon Quest III The Seeds of Salvation)* | 47 (0x2F) |
| 04 | ドラゴンクエストⅢ ～そして伝説へ～ *(Dragon Quest III The Seeds of Salvation)* | 46 (0x2E) |
| 05 | ドラゴンクエストⅢ ～そして伝説へ～ *(Dragon Quest III The Seeds of Salvation)* | 61 (0x3D) |
| 06 | ドラゴンクエストⅢ ～そして伝説へ～ *(Dragon Quest III The Seeds of Salvation)* | 35 (0x23) |
| 07 | ドラゴンクエストⅢ ～そして伝説へ～ *(Dragon Quest III The Seeds of Salvation)* | 37 (0x25) |
| 08 | ドラゴンクエストⅣ ～導かれし者たち～ *(Dragon Quest IV Chapters of the Chosen)* | 56 (0x38) |
| 09 | ドラゴンクエストⅣ ～導かれし者たち～ *(Dragon Quest IV Chapters of the Chosen)* | 67 (0x43) |
| 10 | ドラゴンクエストⅣ ～導かれし者たち～ *(Dragon Quest IV Chapters of the Chosen)* | 44 (0x2C) |
| 11 | ドラゴンクエストⅣ ～導かれし者たち～ *(Dragon Quest IV Chapters of the Chosen)* | 49 (0x31) |
| 12 | ドラゴンクエストⅤ ～天空の花嫁～ *(Dragon Quest V Hand of the Heavenly Bride)* | 52 (0x34) |
| 13 | ドラゴンクエストⅦ ～エデンの戦士たち～ *(Dragon Quest VII Fragments of the Forgotten Past)* | 36 (0x24) |
| 14 | ドラゴンクエストⅧ ～空と海と大地と呪われし姫君～ *(Dragon Quest VIII Journey of the Cursed King)* | 51 (0x33) |
| 15 | ドラゴンクエスト 少年ヤンガスと不思議のダンジョン *(Dragon Quest Young Yangus & the Mystery Dungeon)* | 57 (0x39) |
| 16 | スライムもりもりドラゴンクエスト 衝撃のしっぽ団 *(Slime MoriMori Dragon Quest Shougeki no Shippo Dan)* | 58 (0x3A) |
| 17 | スーパーマリオブラザーズ(FC) *(Super Mario Bros. (NES))* | 63 (0x3F) |
| 18 | スーパーマリオブラザーズ(FC) *(Super Mario Bros. (NES))* | 48 (0x30) |
| 19 | スーパーマリオブラザーズ2(FC) *(Super Mario Bros.: The Lost Levels)* | 40 (0x28) |
| 20 | スーパーマリオブラザーズ3(FC) *(Super Mario Bros. 3 (NES))* | 42 (0x2A) |
| 21 | スーパーマリオブラザーズ3(FC) *(Super Mario Bros. 3 (NES))* | 43 (0x2B) |
| 22 | スーパーマリオブラザーズ3(FC) *(Super Mario Bros. 3 (NES))* | 69 (0x45) |
| 23 | スーパーマリオワールド(SFC) *(Super Mario World (SNES))* | 45 (0x2D) |
| 24 | スーパーマリオワールド(SFC) *(Super Mario World (SNES))* | 38 (0x26) |
| 25 | スーパーマリオワールド(SFC) *(Super Mario World (SNES))* | 68 (0x44) |
| 26 | スーパーマリオサンシャイン(GC) *(Super Mario Sunshine (GCN))* | 64 (0x40) |
| 27 | Newスーパーマリオブラザーズ(DS) *(New Super Mario Bros. (DS))* | 62 (0x3E) |
| 28 | スーパーマリオRPG(SFC) *(Super Mario RPG (SNES))* | 66 (0x42) |
| 29 | スーパーマリオ　ヨッシーアイランド(SFC) *(Super Mario World 2: Yoshi's Island)* | 60 (0x3C) |
| 30 | スーパーマリオ　ヨッシーアイランド(SFC) *(Super Mario World 2: Yoshi's Island)* | 41 (0x29) |
| 31 | スーパーマリオカート(SFC) *(Super Mario Kart (SNES))* | 65 (0x41) |
| 32 | スーパーマリオスタジアム ミラクルベースボール(GC) *(Mario Superstar Baseball (GCN))* | 55 (0x37) |

16 of the tracks are from Dragon Quest games and 16 from Super Mario games. The largest share, five, comes from Dragon Quest III.

## In the code

`ColleBgm_HandleInput` plays the entry of the table at `0x0223702C` (overlay 1) through `Snd_PlayBgm`. `ColleBgm_SetTitleTexts` takes the one or two title lines from the table at `0x022370AC`; the titles are ThemeParkSysMsg 121–147.

## Sources

- The ROM, through the tables and functions named above.
