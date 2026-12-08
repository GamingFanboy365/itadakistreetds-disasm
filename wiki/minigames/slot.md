# いただきスロット (slot machine)

[Wiki index](../README.md) · [All minigames](README.md)

Overlay 20, files under `/casino/casino1/`, casinoMsg 0–37.

## Paylines

`Slot_CheckLines` checks five lines: the three rows and
the two diagonals. `Slot_PayLine` pays each line by the symbol numbers on
it (`level` is the player's level, player +0x1B8):

| Line | Prize |
|---|---|
| three of symbol 0 | 500 × level G |
| three of symbol 1 | result 1 → card 101 (`ChanceEvt_Warp`) |
| three of symbol 2 | 5 × level shares in the district with the highest price (`District_FindHighestPrice`, `Stock_TransferShares`) |
| three of symbol 3 | one どこでもカード *(Anywhere Card)*, if the player holds fewer than 9 |
| three of symbol 4 | 100 × level G |
| symbol 4, symbol 4, other | 30 × level G |
| symbol 4, other | 10 × level G |

Which picture each symbol number is drawn with has not been traced here.

## Two cabinets

The overlay has two looks, chosen by the scene's +0xCE: the OBJ palette
(`casi1_obj.icl` or `casi1_obj2.icl`) and the result sounds change, and
when +0xCE is 0, casinoMsg 30–33 replace 5, 6, 7 and 10 (`Slot_UpdatePlay`).
What sets +0xCE has not been traced.
