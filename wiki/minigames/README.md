# Casino minigames

[Wiki index](../README.md)

A casino square starts one of four minigames, each in its own overlay and
file folder. `casinoMsg.itms` holds their messages in this order (see
[docs/overlays.md](../../docs/overlays.md)).

| Game | Overlay | Files | casinoMsg |
|---|---|---|---|
| [いただきスロット *(Itadaki Slot)*](slot.md) | 20 | `/casino/casino1/` | 0–37 |
| [あみだドカン *(Pipe Ladder)*](amida.md) | 21 | `/casino/casino2/` | 38–64 |
| [モンスターコロシアム *(Monster Colosseum)*](colosseum.md) | 23 | `/casino/casino3/` | 65–114 |
| [銀のタロット *(Silver Tarot)*](tarot.md) | 22 | `/casino/casino4/` | 115–201 |

## Results that play as cards

Some outcomes are not applied by the minigame itself. It stores a result
number (1–11) at `0x02228CD8` +0x218, and back on the board
`BoardCasino_StartResultCard` runs it through the chance-card machinery
(`Chance_Begin`) as a card past the 100 real ones; their handlers are
entries 101–111 of the table at `0x0222402C`
([chance cards](../chance_cards.md)). `BoardCasino_Begin` clears the value
before each game.

| Result | Card | Handler | Set by |
|---|---|---|---|
| 1 | 101 (0x65) | `ChanceEvt_Warp` | slot |
| 2 | 102 (0x66) | `ChanceEvt_RaiseShopPrice` | あみだドカン *(Pipe Ladder)* |
| 3 | 103 (0x67) | `ChanceEvt_OwnShopsOneTurnFee` | あみだドカン *(Pipe Ladder)* |
| 4 | 104 (0x68) | `CasinoEvt_OneTurnEffect` | 銀のタロット *(Silver Tarot)* |
| 5 | 107 (0x6B) | `CasinoEvt_Cards6A6B6D` | 銀のタロット *(Silver Tarot)* |
| 6 | 108 (0x6C) | `CasinoEvt_OneTurnEffect` | 銀のタロット *(Silver Tarot)* |
| 7 | 110 (0x6E) | `CasinoEvt_PaperShopsToStraw` | 銀のタロット *(Silver Tarot)* |
| 8 | 105 (0x69) | `CasinoEvt_OneTurnEffect` | 銀のタロット *(Silver Tarot)* |
| 9 | 109 (0x6D) | `CasinoEvt_Cards6A6B6D` | 銀のタロット *(Silver Tarot)* |
| 10 | 111 (0x6F) | `CasinoEvt_MovePlayersAway` | 銀のタロット *(Silver Tarot)* |
| 11 | 106 (0x6A) | `CasinoEvt_Cards6A6B6D` | 銀のタロット *(Silver Tarot)* |
