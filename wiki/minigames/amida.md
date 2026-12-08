# あみだドカン

[Wiki index](../README.md) · [All minigames](README.md)

Overlay 21, files under `/casino/casino2/`, casinoMsg 38–64.

The player picks one of three pipes (`Amida_HandlePipeChoice`). The
connections are shuffled each time (`Amida_BuildRandomLayout`), and the three
rooms below get a random arrangement of items (`Amida_CreateRoomItems`).
`Amida_GivePrize` pays by the kind of item reached (`AmidaItem_GetKind`):

| Item kind | Prize |
|---|---|
| 0, 4, 5 | coins × 10 × level G (`Amida_CalcCoinPrize`) |
| 2, 6 | one どこでもカード *(Anywhere Card)* |
| 7 | result 2 → card 102 (`ChanceEvt_RaiseShopPrice`) |
| 8 | result 3 → card 103 (`ChanceEvt_OwnShopsOneTurnFee`) |
| 1, 3 | nothing |
