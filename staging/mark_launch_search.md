# A boat launch with a small lot: a shore search over Oxgate's lake

*Mark, 2026-12-23, evening. Map data and python only: no game copy was run. Script: `staging/mark_launch_search.py`
(`python3 staging/mark_launch_search.py . found.json`, about two minutes).*

## What was searched

- **Where.** The whole shore of the lake, the earthwork `oxgate_water` in `mods/base/maps/region.json`. Its line's land-facing stretches were walked every 20 m. The east edge in the main river and the closing past the map's south and west edges were left out. At each place the water's edge was found along the line's inward normal, where the ground first goes under 0, the lake's level. That gave 801 places on the shore, and every second one was tried.
- **The lot.** L6's own measure (`tools/oxgate_lakeside.gd` at 01f3aaabd, `_footprint`): the ground on a 1 m grid over the whole footprint. A place passes when the **relief** (highest less lowest) is **under 0.5 m**.
  - Sizes were tried largest first. The largest is L6's own 39 x 18 m, then 32 x 16, 26 x 14, 22 x 12, 18 x 10 and 14 x 8.
  - Each was tried facing the water square on and turned 15 or 30 degrees either way.
  - Each was tried with its water edge 0 to 156 m back from the water's edge, the nearest fitting setback kept.
- **The ramp's foot.** From the middle of the lot's water edge, straight on in the direction it faces, to the first place where the water is at least **0.75 m deep**. That is the motorboat's draught (0.25 m, `mods/base/vehicles/motorboat.json` `boat.draft`) plus 0.5 m under the keel. The 0.5 m is my margin (E). The report gives the ramp's length and its mean slope from the lot's top down to that depth.
- **The road.** The distance from the middle of the lot's back edge to the nearest road, out of the map's `ways` and its `roads` and `main_roads`. Oxgate's blocks are scenes with `"roads": false`, so their streets are the ways.

**The ground.** It is worked out the way `tools/check_earth.py` does it:
- the corners with the square's ramp;
- every earthwork within 400 m of the lake, shaped in map order (levels by rule 2, ramps by rule 4).

## What it cannot see

- **The land's roll, and this matters most.** The country's `rough` is 2.5 m, and it is taken out only inside a bare earthwork's line.
  - Only the first place below has part of its lot inside one, and the last has two of its four corners inside.
  - Everywhere else the game's ground can lie up to about 2.5 m either side of what is measured here. So the relief under 0.5 m holds for the land before the roll, not yet for the game's ground.
  - The python cannot work out the roll: `make_oxgate_water.py` reads it from the game (`--oxwater-roll`).
  - **Before the model is made, L6 must be run in the game at the chosen place.** Either the lot's top is set at the roll's highest, or a flat earthwork (like `oxgate_water_flat`) takes the roll out under it.
- **Other things the ground leaves out:** block pads and the ways' own shaping. No lot below lies within 200 m of a road, so the ways do not matter here.
- **Ramp slope.** A launch ramp wants 1 in 8 (0.125) or gentler, the rule earthwork ramps keep (E4). Most of the shore is the 27-degree bank under level land 13 to 27 m up: 390 of the 399 places that fit a lot fit the full 39 x 18 m, but their ramps run at about 1 in 2.6. Only 42 places have a mean slope of 0.2 or gentler, and they are where the five below come from.

## The best five

Ranked by how they serve a launch: a ramp no steeper than 1 in 8 where possible, then the road's distance, then the lot's size. Positions are the middle of the lot's water edge, in metres (x, z). The lot runs from there back away from the water. Facing is the direction the ramp runs down to the water, as a compass bearing (0 is north, -z; 90 is east, +x).

| # | Lot's water edge (x, z) | Largest footprint, facing | Relief (no roll) | Lot's top | Ramp to 0.75 m of water | Ramp's foot (x, z), depth there | Road |
|---|---|---|---|---|---|---|---|
| 1 | (-3215, 9769) | 39 x 18 m, bearing 86 | 0.43 m | 16.5 m | 235 m, 1 in 13.6 | (-2981, 9752), 0.94 m | 220 m, `row_6_1` |
| 2 | (-2228, 8186) | 39 x 18 m, bearing 93 | 0.42 m | 13.3 m | 114 m, 1 in 8.1 | (-2114, 8191), 0.79 m | 479 m, `main_street_east` |
| 3 | (-1928, 7927) | 39 x 18 m, bearing 100 | 0.41 m | 6.9 m | 81 m, 1 in 10.6 | (-1849, 7941), 0.78 m | 645 m, `main_street_east` |
| 4 | (-1658, 7676) | 39 x 18 m, bearing 126 | 0.40 m | 2.5 m | 28 m, 1 in 8.6 | (-1636, 7693), 0.89 m | 884 m, `main_street_east` |
| 5 | (-8440, 9996) | 26 x 14 m, bearing 142 | 0.41 m | 17.7 m | 127 m, 1 in 6.9 | (-8362, 10097), 1.11 m | 435 m, `row_6_1` |

**About each place.**

1. **This is today's launch** (square (-31, 98), the draw that `make_oxgate_water.py` cut for its ramp). Its water edge's corner lies inside the lake's bare lines, `oxgate_water_flat` among them, so no roll there; the other three corners are outside. It is the gentlest ramp and the nearest road, because the draw was made for exactly this. The ground search gives no better place: the lot is right and the fault L6 found is the lot's own height, not the place.
2. **The east bank by the arm's mouth.** The foot is in `oxgate_water` and `oxgate_arm_mouth`. The ramp is just at 1 in 8 down existing ground. The road is 480 m away, so it needs a track.
3. **The low east shore**, the bank 7 m up. The ramp is gentle, but the road is 650 m away.
4. **The east end, near where the lake meets the main river.** The land is only 2.5 m up and the ramp is 28 m, the cheapest ramp on the shore. The road is the farthest (880 m), and two of the lot's four corners lie inside the lake's bare lines.
5. **The west end, by the gorge's point.** Two of the lot's corners lie inside `oxgate_gorge_point`, a bare earthwork, so no roll there. Its ramp at 1 in 6.9 is steeper than 1 in 8, and it fits only 26 x 14 m.

The ramp's slope is the land's own, not a cut ramp's. At 1 and 5 it could be cut to 1 in 8 as the draw at 1 was.

## Recommendation (E)

Keep 1, today's place. It fits L6's full 39 x 18 m footprint, has the nearest road and the gentlest ramp, and part of it already lies inside the bare lines. Mend the lot's height to L6 there rather than moving the launch. If a second launch is ever wanted, 2 is the next: a 1 in 8 ramp on the existing bank and the full footprint, but a track of about 480 m to `main_street_east`.

## Owed

- L6 in the game at the chosen place (the roll).
- Whether a 0.75 m depth at the foot is what the boat's builder wants (E).
