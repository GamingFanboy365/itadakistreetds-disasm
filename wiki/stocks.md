# Stocks

[Wiki index](README.md)

Every district has a stock price, and players hold shares district by
district. The functions below are in the ARM9 binary unless an overlay is
named; their addresses are in `config/symbols.txt`.

## Price

`District_CalcStockPrice` computes the price (district +0x22) from the sum of
the district's shop values, its square count (+0x1C) and a price factor
(+0x24, 4.12 fixed point, 0x1000 = 1):

    price = ((value sum × 176 × factor >> 12) / square count) >> 12,   clamped to 1–65535

`District_Reset` starts each district with factor 0x1000 and no shares.

## What moves the factor

- **Trading.** `Stock_Buy` and `Stock_Sell` add and subtract the shares
  traded to a net count (district +0x34). `District_ApplyNetTrades` (called
  from `NotEnoughMoney_UpdateStockPrices` in overlay 0, which also shows the
  price-change panel) applies it through `Stock_AdjustFactorForTrades`: a net
  count of 10 or more multiplies the factor by 0x111F / 0x1000 (×1.070), −10
  or less by 0xEE1 / 0x1000 (×0.930), with rounding. It then clears the net
  count and recomputes the price from the current value sum (+0x30).
- **Events.** `District_ChangePriceFactor` multiplies the factor by
  (100 + percent) / 100 (`Stock_ApplyFactorPercent`), for example from the
  chance cards that raise or lower a district's stock
  ([chance cards](chance_cards.md), `ChanceEvt_AreaSlot2`).

The factor is kept between 0x173 and 0x1745C in both cases.

The multipliers are 0x111F and 0xEE1 of 0x1000, which is about 7.0% either way.

## Buying and selling

- A trade costs shares × price × percent / 100 (`District_ShareCost`). The
  percent is 100 for ordinary trades. For chance cards 38 and 59
  `ChanceEvt_BuyStock` stores 110 and 90; for cards 35 and 69
  `ChanceEvt_SellStock` stores 35 and 20 (texts on the
  [chance cards](chance_cards.md) page).
- `Stock_CalcAffordableShares` limits one purchase to 99 shares, and
  `Player_BuyShares` caps a player's holding in a district at 999.
- `Player_BuyShares` also adds the shares to the district's total held
  (+0x2C).

## Shareholder payouts

When a player pays at a shop, `Landing_CalcPaymentShares` (overlay 0) works
out each player's share with `District_CalcShareholderAmount`:

    amount × shares / (5 × total shares held in the district)

and, for a holder of fewer than 5 shares, that result × shares / 5. A player
holding every share in the district gets a fifth of the payment.

## Sources

- The ROM, through the functions named above.
