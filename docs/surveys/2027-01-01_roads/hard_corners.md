# Hard corners: roads that only change direction

Survey of main at 7105611ec. Nothing in the game was changed. The owner asked for this list first.

**16 open country corners are dead-square right angles at 45 mph with no other road joining.** The game draws them as a mitred point (read in `core/ways.gd`).

A curve for 45 mph needs a radius of about 217 m at 4% banking (AASHTO Green Book 2011, Table 3-7, read through Florida DOT 2018 Table 122.5.5). Iowa's guide (Instructional Memorandum 3.210) gives 179 m, because it allows steeper banking (8%). **Use 179 m: it is the Midwest figure.** The table below keeps 217 m, the wider case; at 179 m a curve takes 179 m of each road and cuts 74 m inside the corner. Posted 30 mph: 76 m. Posted 20 mph: 26 m.

| Id | x, z | Roads | Radius at 45 mph / road used each side / cut inside the corner, m | In the way |
|---|---|---|---|---|
| HC001 | -9650, -9650 | row_-6_1 + col_-6_1 | 217 / 217 / 90 | Nothing built within 4 km. The old highway passes 163 m away, farther than the curve cuts in (90 m). |
| HC002 | -9650, 4750 | col_-6_1 + row_3_1 | 217 / 217 / 90 | field and trees only; nothing built |
| HC003 | -3250, -3250 | col_-2_1 + row_-2_1 | 217 / 217 / 90 | field only; nothing built. River 347 m off: check the slope |
| HC004 | -3250, 9550 | col_-2_2 + row_6_1 | 217 / 217 / 90 | field and trees only; nothing built |
| HC005 | -1650, 6350 | col_-1_2 + row_4_1 | 217 / 217 / 90 | The raised bank of a bridge (oxgate_arm_row_4_1_fill_east) and the river 334 m off. A full curve does not fit without moving the bridge bank. |
| HC006 | -50, 9550 | col_0_2 + row_6_2 | 217 / 217 / 90 | field and trees only; nothing built |
| HC007 | 3150, -3250 | col_2_1 + row_-2_2 | 217 / 217 / 90 | field only; nothing built |
| HC008 | 3150, 3150 | row_2_2 + col_2_2 | 217 / 217 / 90 | open ground; nothing built |
| HC009 | 4750, 1550 | row_1_2 + col_3_2 | 217 / 217 / 90 | open ground; nothing built |
| HC010 | 6350, -1650 | col_4_2 + row_-1_2 | 217 / 217 / 90 | field only; nothing built |
| HC011 | 7950, -3250 | row_-2_2_east + col_5_1_south | 217 / 217 / 90 | field only; nothing built. River 240 m off: check the slope |
| HC012 | 9550, -9650 | row_-6_1 + col_6_1 | 217 / 217 / 90 | field and trees only; nothing built |
| HC013 | 9550, -4850 | col_6_1 + row_-3_2 | 217 / 217 / 90 | trees only; nothing built |
| HC014 | 9550, -1650 | row_-1_2 + col_6_2 | 217 / 217 / 90 | field and trees only; nothing built |
| HC015 | 9550, 9550 | col_6_2_south + row_6_2 | 217 / 217 / 90 | trees only; nothing built |
| HC074 | -3350, 1550 | main_roads[17] + row_1_1 | 217 / 217 / 90 | Four lots (squares -33,13; -33,14; -34,13; -34,14) and the next junction 100 m away. Needs a slower, tighter curve. |

## Three sharp bends, not right angles

Also points, not curves, with no other road joining. Radii are for their own design speed.

| Id | x, z | Turn | Roads | Radius, m | In the way |
|---|---|---|---|---|---|
| HC016 | 7650, -5250 | 53 | lake_town_link + damhead_service | 113 | trees |
| HC075 | 6950, 5450 | 49 | quarry_town_street_ew + quarry_town_link | 113, or 26 at 20 mph | lots, fields |
| HC076 | -7050, 6750 | 49 | farm_town_link + farm_town_street_ew | 113, or 26 at 20 mph | lots |

## Town edges, listed apart (16)

20 to 22 mph streets. Small curves (13 to 26 m radius) or a proper street corner would do.

| Id | x, z | Turn | Roads |
|---|---|---|---|
| HC077 | -7550, 9050 | 89 | roads[16] + oxgate_kiln_end |
| HC078 | -7450, 6050 | 90 | roads[44] + roads[54] |
| HC079 | -7250, 7650 | 90 | roads[24] + roads[24] |
| HC080 | -7250, 8750 | 90 | roads[14] + roads[19] |
| HC081 | -7050, 6050 | 90 | roads[54] + roads[54] |
| HC082 | -6950, 6450 | 90 | roads[41] + roads[43] |
| HC083 | -6750, 9250 | 90 | roads[11] + roads[17] |
| HC084 | -5950, 8450 | 90 | roads[5] + roads[4] |
| HC085 | -5550, 8150 | 90 | roads[36] + roads[38] |
| HC086 | -7350, 9350 | 61 | roads[21] + oxgate_bottom_street |
| HC087 | -1150, -250 | 90 | street home_plot + street home_plot |
| HC088 | -1150, -150 | 90 | street home_plot + street home_plot |
| HC089 | -250, 1050 | 90 | street home_plot + street home_plot |
| HC090 | -150, 1050 | 90 | street home_plot + street home_plot |
| HC091 | 350, -650 | 90 | street house_plot + street house_plot |
| HC092 | 350, -550 | 90 | street house_plot + street house_plot |

## City street grids, listed apart (55)

Square corners are normal here. Listed in `hard_corners_full.csv` only.

## Where the 15 country ones are made

`tools/make_region.py`, `build()`: each country row and column is a straight run that stops at the line where the other starts, so the ends meet at a point. One rule there could curve most of them at once. HC074 is a row ending on a `main_roads` run.

## How it was checked

- Codex counted them from the map data. Claude wrote a separate small count: all 16 came up in both.
- Claude measured the distance from each corner to the nearest built square, other road and river.
- Inferred: the footprint of trees and fields (worked out from the planting rules).
- Not checked: nobody drove them, and ground slope along the new curves was not measured.
- Smaller bends under the minimum radius are in `hard_corners_full.csv`; ramps and West Ox are marked `in_flight`.
