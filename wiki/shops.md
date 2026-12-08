# Shops

[Wiki index](README.md)

Shop squares (type 11, お店 *(Shop)*) are read from the board data with two numbers:
a starting value (square record "value", kept at square +4) and a base fee
(square +6); see [docs/formats/board.md](../docs/formats/board.md). The
current value is square +0x14.

## Fee

`District_CalcSquarePayment` sets a shop's fee (square +0x18):

    fee = ((2 × value − starting value) × multiplier × base fee >> 12, rounded) / starting value,   at least 1

An unchanged shop with the multiplier at 1 charges its base fee. The
multiplier comes from `Board_GetPaymentMultiplier` (table `0x020B6A10`, 4.12
fixed point), by the number of squares in the district (district +0x1C) and
the number of them the shop's owner holds:

| Squares in district | 1 owned | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 1 | 1 |  |  |  |  |  |
| 2 | 1 | 2 |  |  |  |  |
| 3 | 1 | 2 | 3.75 |  |  |  |
| 4 | 1 | 1.25 | 2.5 | 5 |  |  |
| 5 | 1 | 1.25 | 2 | 3.25 | 6 |  |
| 6 | 1 | 1.25 | 2 | 2.75 | 4.25 | 6.75 |

When a player lands, `Square_CalcPayment` adjusts the fee by the square's
flags (square +0xE: one bit gives ×13/10, one halves it, one doubles it, one
sets it to 100, two can make it 0) and by the lander's flags (player +0x1BA:
one halves it, one can make it 0).

## Maximum value (investment room)

`Square_UpdateMaxValue` sets square +0x16 to the starting value plus
`District_CalcMaxValueBonus`: the starting value × the factor from table
`0x020B6A58` (4.12 fixed point, same indexing). `Square_GetInvestRoom` is
max(0, maximum − current value), the most that can still be invested.

| Squares in district | 1 owned | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 1 | 0.5 |  |  |  |  |  |
| 2 | 0.5 | 2 |  |  |  |  |
| 3 | 0.5 | 2 | 5 |  |  |  |
| 4 | 0.5 | 1 | 3 | 9 |  |  |
| 5 | 0.5 | 1 | 3 | 9 | 11 |  |
| 6 | 0.5 | 1 | 3 | 9 | 11 | 13 |

## Grade

`Square_CalcGrade` sets square +0x1C from the fee (square +0x18). For a shop
(type 11, or a vacant plot built up as kind 7, 木の店 *(Wood Shop)*) it is 2–7 at 50, 100,
300, 1000, 3000 and 5000 G or more, otherwise 1. For a plot built up as kind 2
(サーカス小屋 *(Circus)*) it is 2–4 at 500, 1000 and 2000 G or more, otherwise 1. Other
squares are grade 1. `BoardCmdUpdate36_InvestInSquare` plays the rank-up
effect when an investment changes the grade.

## Vacant plots

A type 12 square (空き地 *(Vacant Plot)*) keeps a lot kind at square +2. The names come from
the table at `0x020B69B0` and the build cost from `Lot_GetKindValue`
(`0x020B69F0`):

| Kind | ROM name | Value |
|---|---|---|
| 0 | 空き地 *(Vacant Plot)* | 200 |
| 1 | せきしょ *(Checkpoint)* | 200 |
| 2 | サーカス小屋 *(Circus)* | 200 |
| 3 | 気球のりば *(Balloonport)* | 200 |
| 4 | しんでん *(Shrine)* | 200 |
| 5 | さかば *(Bar)* | 200 |
| 6 | 土地屋 *(Estate Agency)* | 200 |
| 7 | 木の店 *(Wood Shop)* | 1000 |

Kind 0 has the same name as the square type. `Square_BuildOnLot` sets the kind and gives the
square that value. For kind 2 the fee follows `Square_Kind2BaseForValue`:
values 200, 300, 400 and 500 give fees 100, 500, 1000 and 2000.

## Sources

- The ROM, through the functions and tables named above.
