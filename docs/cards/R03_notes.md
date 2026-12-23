# R03 notes: what the digger of W3 starts from (prep, 2026-12-23 18:30)

*Written by Claude, on the PC.* Only Python and git were used for these notes; no game was run. Every figure below was read from
`mods/base/maps/region.json` and `tools/make_oxgate_bigriver.py` as they stood at `80a0b9b7b` (Iteration 1009, W1 on main),
or computed from them with `BUILT` set in memory, never written. Anything not read that way is marked NOT CHECKED.

## The generator

- `tools/make_oxgate_bigriver.py` (check `OXGATE_BIGRIVER`; game half `tools/oxgate_bigriver.gd`). One closed line dug from the
  gorge's north end (z 7750) upstream: `upstream()` is `ARM[::-1] + RIVER_BEFORE_SPLIT[::-1]`, `centre(upto)` stops at
  `PIECE_ENDS[upto]`, `BUILT` says how many pieces are cut (1 = W1, 2 adds W2, 3 adds W3). So W3 is `BUILT = 3` once W2 is on main;
  it cannot be dug from the map's edge inward on its own.
- **This branch fills `RIVER_BEFORE_SPLIT`** and leaves `BUILT = 1`. The list is `FLOWS` (the 14 places from the edge to x -9411,
  already in the file) followed by the 13 places from (-9362.5, 5542.1) to (-8787.5, 5566.1). Together they are the plan's
  stretch "the river, before the split" (`docs/cards/data/oxgate_ring.json`): all 28 of its places except the last. The last,
  (-8772.1, 5578.9, 160.0), is already `ARM[0]`, and listing a place twice gives a curve segment of zero length, which makes
  `centre()` divide by zero.
- **Shown to change nothing that is cut:** with the list in, `earthworks()` returns exactly the two earthworks stored in the map
  (compared as JSON, not to a tolerance), and `python tools/make_oxgate_bigriver.py` prints the same 16 lines as before the change,
  ending `OXGATE_BIGRIVER: PASS`. The list is read whatever `BUILT` is, but adding these places does not change the curve as far
  back as W1's end.

## The join with R02

- W2 ends at `PIECE_ENDS[1]` = (-8772.1, 5578.9), 160 m of water, in a half ellipse of ground reaching `END_DEEP` 72 m past it.
  W3 opens it: `BUILT = 3`, and the `seamreef` fault (a bar 0.5 m over the water across the river at the end of the last piece
  but one) must FAIL there.
- The bank tops along W2 and W3 stand 78 to 82 m behind the water's edge, not the card's 46 to 57 m (R03) or 57 to 67 m (R02).
  The reason: the generator's face is a smoothstep over `FACE` 112 m, and the water's edge falls where the land reaches 0. For
  19.6 m of land that is 78 m in; for 25 m of land, 80 to 82 m. The steepest fall measured across the two crossings below is 18.0
  and 21.5 degrees.
- The smaller arm leaves from the same place ((-8771.2, 5577.1), 48.1 m wide, stretch "smaller arm, north and east"). It belongs
  to R04 onwards and is not in this tool. How its mouth meets this line is NOT KNOWN.

## The west edge, where the water comes in

- The map's west edge is x -10,050 (`extent` west -100). The plan's first place, (-10048.9, 5503.9), is 1.1 m inside it.
- Between x -10,300 and -8,650 and z 5,250 and 5,850 the map holds **no square, no grid square, no railway or other line, no
  river, canal or water, no earthwork, no home, no tree stand and no named place**. The only thing there is the road `col_-6_1`
  (`country`, 2 lanes), running north to south at x -9650: crossing 1. The water's path is open.
- Section: `country_south_west` ("The country south-west of the city", kind country, state open; `tools/map_sections.json`).
- The land at the edge's corners (x -10,050) is 17.8 m at z 5450, 18.2 at z 5550 and 18.6 at z 5650. It rises 0.3 m every
  100 m eastwards and 0.4 m every 100 m southwards. Past the edge the ground keeps the last corners' height (`Ground.corner`
  clamps to them).
- Woods by rule: `core/square.gd` places nothing by rule inside a bare earthwork's line (rule 6), so no trees grow in the cut.
  Whether the far view shows the water is NOT CHECKED (the generator says it does not, marked (E)).
- **Running off the edge (E, the cheapest way):** the line carries straight on past the last place, the way the lake runs 180 m
  past the south edge (`PAST_EDGE` in `tools/make_oxgate_water.py`), instead of closing in its half ellipse inside the map. Going
  straight on, 16.4 degrees south of west, 151.8 m wide, the places are (-10096.9, 5489.8) at 50 m, (-10144.8, 5475.7) at 100 m,
  (-10192.8, 5461.6) at 150 m and (-10221.6, 5453.2) at 180 m. How the generator ends an open line is for W3 to write. The lake's
  `wall` fault (the edge left dry) is the one to copy.

## Crossing 1, `col_-6_1`, and crossing 2, `row_4_1`

Both crossings take `kit_bridge_road_300` (`staging/gemini/PACK.md`, table "The twelve crossings"). The ground in the table is
the generator's: W3 at `BUILT = 3` for crossing 1, W2 at `BUILT = 2` for crossing 2. The kit is laid square to the road, its zero
over the water's middle, with the deck level with the higher bank.

| | `col_-6_1` (W3) | `row_4_1` (W2) |
|---|---|---|
| Water across the road | 166 m (plan 169), middle (-9650, 5583) | 156 m (plan 168), middle (-8694, 6350) |
| Cut back to within 0.25 m of the land | 161 m each side of the middle | 158 and 160 m |
| Land at the two ends | 19.0 north, 20.3 south | 24.7 west, 25.4 east |
| Deck (top of road) | 20.3 | 25.4 |
| Ground at the kit's ends, +/-150 m | 1.6 and 2.4 m under the deck | 1.6 and 2.0 m under the deck |
| Bank piers, +/-105 m | on dry face, 6.0 and 6.4 m over the water | dry, 9.7 and 8.4 m |
| Water piers, +/-35 m | on the bed, foot 8.5 m into it | on the bed, foot 3.4 m into it |
| Room for a boat, middle 40 m | 10.8 m under the lowest steel (the river lamps, -9.48) | 15.9 m |

Misfits:

1. The cut is about 322 m from bank top to bank top and the kit is 300 m long. So for the last 11 m on each side, past the
   abutment, the road's deck stands up to 2.4 m over the bank's falling top. Filling the ground there, or bringing the road down
   to the deck, is for whoever places the bridge.
2. The two banks differ in height, by 1.3 m at crossing 1 and 0.7 m at crossing 2, but the kit is level. On the lower side the
   road has to climb to the deck.
3. The kit's truss is not part of its solid shape: only the railings, piers, bents and abutments are solid. A boat or a person
   that reaches the truss would pass through it. NOT CHECKED in the game.

None of the other five models is long enough, or carries a two-lane country road.
