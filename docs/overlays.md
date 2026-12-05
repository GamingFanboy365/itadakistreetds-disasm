# Overlays

What each ARM9 overlay contains, judged only from the file paths and strings
its code references (from `tools/xref.py`). "Function count" is what the
disassembler found. Purposes are kept to what that evidence shows; anything
unconfirmed is marked as such.

| Overlay | Load address | Functions | Evidence | Contents |
|---|---|---:|---|---|
| ov00 | 0x021CA160 | 1803 | `/sys/chancecard.bin`, `/sys/bg/chance_*.isc`, `/sys/bg/kyoubai_*.isc` (競売 = auction), `tutorial/rule` | The board game itself: chance cards, auctions, rules tutorial |
| ov01 | 0x021CA160 | 1051 | `/Other_scene/shop`, `avatar_select`, `collection`, `avatar_trade`, `lobby` | Menus and other scenes: shop, avatar selection/trade, collection, lobby |
| ov02 | 0x021CA160 | 199 | `/Other_scene/result_prize/…`, `/Other_scene/ending/…` (`staff_roll_04.icg`) | Results / prize screens and the ending (staff roll) |
| ov03 | 0x021CA160 | 1112 | `MELCO`, `ESSID-AOSS` (Buffalo AOSS setup), layout files `char/*.nsc.l` | Nintendo Wi-Fi Connection settings utility (with the AOSS one-touch setup library) |
| ov04–ov19 | 0x0224E7A0 | 0–39 each | ov06 `Effect/eff_data.bin`, ov12 `/map/map_data.bin`, ov17 `hontai`; the rest reference no strings | Small overlays sharing one slot; purposes not yet identified. ov19 contains no code the disassembler could find |
| ov20 | 0x02251120 | 17 | `/casino/casino1/…` (backgrounds `casi1_bg_u0_dq.isc`, `casi1_bg_u0_mario.isc`) | Casino game 1 |
| ov21 | 0x02251120 | 116 | `/casino/casino2/…` | Casino game 2 |
| ov22 | 0x02251120 | 111 | `/casino/casino4/…` | Casino game 4 |
| ov23 | 0x02251120 | 90 | `/casino/casino3/…` (also uses `casino1` backgrounds) | Casino game 3 |

Which casino game is which (slots, etc.) has not been checked yet.
