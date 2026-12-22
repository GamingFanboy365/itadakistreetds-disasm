# Two-way conversations

[Wiki index](README.md)

Some opponents know each other, and when both are in the match they can talk about you in pairs: one says a line and the other answers. There are 28 pairs, always from the same series, and each has something to say at five different moments.

| No. | Pair |
|---|---|
| 1 | [Dragonlord](characters/00_dragonlord.md) and [Princessa](characters/01_pudding.md) |
| 2 | [Dragonlord](characters/00_dragonlord.md) and [Slime](characters/10_slime.md) |
| 3 | [Princessa](characters/01_pudding.md) and [Slime](characters/10_slime.md) |
| 4 | [Alena](characters/02_alena.md) and [Kiryl](characters/03_kiryl.md) |
| 5 | [Carver](characters/08_hassan.md) and [Alena](characters/02_alena.md) |
| 6 | [Alena](characters/02_alena.md) and [Platypunk](characters/09_platypunk.md) |
| 7 | [Angelo](characters/07_angelo.md) and [Kiryl](characters/03_kiryl.md) |
| 8 | [Bianca](characters/04_bianca.md) and [Slime](characters/10_slime.md) |
| 9 | [Yangus](characters/05_yangus.md) and [Angelo](characters/07_angelo.md) |
| 10 | [Yangus](characters/05_yangus.md) and [Jessica](characters/06_jessica.md) |
| 11 | [Yangus](characters/05_yangus.md) and [Slime](characters/10_slime.md) |
| 12 | [Jessica](characters/06_jessica.md) and [Angelo](characters/07_angelo.md) |
| 13 | [Platypunk](characters/09_platypunk.md) and [Slime](characters/10_slime.md) |
| 14 | [Bowser](characters/16_bowser.md) and [Mario](characters/11_mario.md) |
| 15 | [Mario](characters/11_mario.md) and [Luigi](characters/12_luigi.md) |
| 16 | [Mario](characters/11_mario.md) and [Peach](characters/13_peach.md) |
| 17 | [Yoshi](characters/15_yoshi.md) and [Mario](characters/11_mario.md) |
| 18 | [Wario](characters/17_wario.md) and [Mario](characters/11_mario.md) |
| 19 | [Mario](characters/11_mario.md) and [Toad](characters/20_toad.md) |
| 20 | [Luigi](characters/12_luigi.md) and [Yoshi](characters/15_yoshi.md) |
| 21 | [Waluigi](characters/19_waluigi.md) and [Luigi](characters/12_luigi.md) |
| 22 | [Daisy](characters/14_daisy.md) and [Luigi](characters/12_luigi.md) |
| 23 | [Peach](characters/13_peach.md) and [Bowser](characters/16_bowser.md) |
| 24 | [Peach](characters/13_peach.md) and [Daisy](characters/14_daisy.md) |
| 25 | [Toad](characters/20_toad.md) and [Peach](characters/13_peach.md) |
| 26 | [Birdo](characters/21_birdo.md) and [Peach](characters/13_peach.md) |
| 27 | [Waluigi](characters/19_waluigi.md) and [Wario](characters/17_wario.md) |
| 28 | [Wario](characters/17_wario.md) and [Donkey Kong](characters/18_donkey_kong.md) |

## When they talk

Only on the turn of a player's own character:

1. At the start of the turn, while the round counter is still 0.
2. At the start of the turn, when that player is last with at most 40% of the leader's assets, and the leader has reached 70% of the target but not the target itself.
3. After an investment that raises the worth of the player's own stock by 1000 G or more.
4. When such a rise takes the player's assets past the target.
5. When the player gains a first promotion.

If more than one pair is present, one is chosen at random. Who speaks first changes with the moment and with whether the character is a boy or a girl.

## Two examples

The Dragonlord gives an order, and his servant would rather not:

> Dragonlord: ゆけい！　我がしもべ　スライムよ！　めざわりな　○○を　なき者にせよ！ *(Go, Slime, my servant! Do away with that pesky ○○!)*
>
> Slime: ぷるぷる……　ボクは　○○さんと　なかよくしたいよう。 *(Wobble wobble... But I want to be friends with ○○.)*

Princessa has a plan for the Slime too:

> Princessa: スライムに　ラリホーとなえて　ライバル　へらしちゃおうかな♪ *(I'll cast Snooze on Slime and have one less rival!♪)*
>
> Slime: ぷるぷる……。　ボク　まだ　ねむくないよう。 *(Wobble wobble... But I'm not sleepy yet.)*

## In the code

`AITalk_PickVsTableMsg` holds the rules: a table at `0x02222F88` in overlay 0 with 5 moments × 2 (boy, girl) × 31 pairs of character ids, of which 28 are filled. The lines are talk slots 735 + 102 × moment + 51 (for a girl) + pair, the same slot in both characters' files. `AITalk_PickVsTurnMsg` calls it for moments 1 and 2, `AITalk_PickVsEndMsg` for 3 to 5.

## Sources

- The ROM, through the table and functions named above, and the `AITalk*.itms` messages.
