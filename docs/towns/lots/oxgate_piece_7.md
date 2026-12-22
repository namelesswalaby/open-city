# Piece 7, library and Market Road: lot sheet

Six squares, x -80 to -78, z 77 to 78. From the signed drawing (`tools/plan_oxgate_downtown.py`) and the models on `oxgate/downtown-homes` (fe88f93a3), `oxgate/paint-downtown` (library) and `oxgate/paint-highway` (farm stand). x and z are the model's middle in the world, in metres; turn 0 looks south, 90 east, 180 north, 270 west.

**Lines marked BEYOND need Design's yes: they are not in the signed drawing.** The table below is laid out for the moved Market Road.

## The three answers

### 1. Market Road: move it onto the street corners (BEYOND)

As drawn it crosses five streets between their corners, and the game makes a junction only at a corner. Moved, it runs dead straight at 45 degrees through three corners, and the five crossings become three real junctions. No street has to end.

```
way|place|was|becomes
farm_town_link|end at Water and Main|-8050,7950|stays
farm_town_link|Cherry and First|-7966.7,7850 and -7950,7830|-7950,7850
farm_town_link|Elm and Second|-7883.3,7750 and -7850,7710|-7850,7750
farm_town_link|Depot, now at Third|-7800,7650|-7750,7650
farm_town_link|north of Depot|-7737.5,7575|-7712.5,7575
farm_town_link|from here on|-7675,7500|stays
```

The run, from the north: `-7675,7500; -7712.5,7575; -7750,7650; -7800,7700; -7850,7750; -7900,7800; -7950,7850; -8000,7900; -8050,7950`.

Why it should work: the city's four avenues already cross the streets this way at 16 corners, with lights of three phases (`six_arm_corners` in `core/city_shape.gd`).

Tested on a scratch copy of the map, with the squares really read: as drawn, seven faults of "a way meets a street only at a corner"; moved, none. The sharpest bend is 19.2 degrees (the limit is 20). `check_ways.py` as it stands: 54 checks, 0 failed.

What it moves:

- **Main's landed square -80,79**: one shop is in the way, `Shop147` (corner_b_k at local 3.5, 24.0), whose back corner comes 2 m from the road's middle. Two `kit_shopfront_narrow..._20_painted` at local (-0.25, 29) and (7.25, 29) stand 10 m clear. The road's own model there, `oxgate_main_market`, turns from 39.8 to 45 degrees (`MARKET` in `tools/make_oxgate_main.py`, line 132). The flatiron gains 2.8 m.
- **The co-op in piece 14**: the road crosses the west edge of its yard. The building, as drawn, stays 31 m clear. Not built yet.
- **The library** stands 23 m further east than drawn, still on Market Road and Cherry.
- **Lights or stops**: the drawing has all-way stops at Cherry and Elm. The game gives such corners lights by itself.
- The three slanted squares are the same shape, so one road model can serve all three.

### 2. The feed store

With the road moved, its lot is no longer a triangle. `kit_shopfront_wide_c_painted` fits on Depot, with an open yard 8 m wide beside it and `kit_farm_stand_painted` in the yard. BEYOND: the yard and stand.

If the road stays as drawn, no building fits the triangle: an open yard with the stand.

### 3. The river warehouse

Nothing to shift. The lots are 40 and 38 m. The river warehouse (39.5) takes the first, and `oxgate_boatyard_store` (37.4) was made for exactly the second. Neither is painted yet. Within the drawing.

## Lots

```
square|use|x|z|turn|lot|model|painted|door side|door on
-80,77|river warehouse|-8019|7674.95|180|40x27.9|oxgate_river_warehouse|NO|N|Depot
-80,77|boatyard store|-7980|7674.95|180|38x27.9|oxgate_boatyard_store|NO|N|Depot
-80,77|church|-8026.5|7725.05|0|25x27.9|oxgate_church_portico|NO|S|Elm
-80,77|shop, 3 fl|-8010.25|7724.0|0|9x27.9|kit_shopfront_narrow_b_painted|yes|S|Elm
-80,77|shop, 2 fl|-8000.5|7724.0|0|12x27.9|kit_shopfront_wide_c_painted|yes|S|Elm
-80,77|shop, 2 fl|-7990.75|7724.0|0|7.5x27.9|kit_shopfront_narrow_f_painted|yes|S|Elm
-80,77|shop, 2 fl|-7977.75|7724.0|0|18x27.9|kit_shopfront_wide_d_painted|yes|S|Elm
-80,77|shop, 1 fl|-7964.75|7729.0|0|6.5x27.9|kit_shopfront_narrow_d_20_painted|yes|S|Elm
-79,77|shop, 2 fl|-7935.25|7676.0|180|9x27.9|kit_shopfront_narrow_c_painted|yes|N|Depot
-79,77|shop, 1 fl|-7925.5|7676.0|180|9x27.9|kit_shopfront_wide_d_painted|yes|N|Depot
-79,77|shop, 3 fl|-7913.5|7676.0|180|12x27.9|kit_shopfront_wide_e_painted|yes|N|Depot
-79,77|shop, 2 fl|-7903.75|7676.0|180|7.5x27.9|kit_shopfront_narrow_painted|yes|N|Depot
-79,77|shop, 2 fl|-7894.0|7673.5|180|18x27.9|kit_shopfront_wide_25_painted|yes|N|Depot
-79,77|shop, 2 fl|-7882.0|7676.0|180|10x27.9|kit_shopfront_wide_c_painted|yes|N|Depot
-79,77|shop, 1 fl|-7868.5|7676.0|180|12.5x27.9|kit_shopfront_corner_k_painted|yes|N|Depot
-79,77|shop, 1 fl|-7931.5|7724.0|0|15x27.9|kit_shopfront_corner_b_k_painted|yes|S|Elm
-79,77|shop, 2 fl|-7918.0|7724.0|0|12x27.9|kit_shopfront_wide_c_painted|yes|S|Elm
-79,77|shop, 2 fl|-7906.0|7726.5|0|10x27.9|kit_shopfront_wide_b_25_painted|yes|S|Elm
-79,77|shop, 3 fl|-7894.0|7724.0|0|18x27.9|kit_shopfront_wide_e_painted|yes|S|Elm
-79,77|shop, 3 fl|-7884.25|7724.0|0|7.5x27.9|kit_shopfront_narrow_e_painted|yes|S|Elm
-79,77|shop, 1 fl|-7876.75|7729.0|0|9x27.9|kit_shopfront_narrow_d_20_painted|yes|S|Elm
-79,77|shop, 2 fl|-7867.0|7724.0|0|9x27.9|kit_shopfront_wide_d_painted|yes|S|Elm
-80,78|shop, 2 fl|-8035.25|7776.0|180|9x27.9|kit_shopfront_narrow_c_painted|yes|N|Elm
-80,78|shop, 3 fl|-8025.5|7773.5|180|9x27.9|kit_shopfront_wide_b_25_painted|yes|N|Elm
-80,78|shop, 2 fl|-8013.5|7776.0|180|12x27.9|kit_shopfront_wide_d_painted|yes|N|Elm
-80,78|shop, 2 fl|-8003.75|7776.0|180|7.5x27.9|kit_shopfront_narrow_f_painted|yes|N|Elm
-80,78|shop, 2 fl|-7994.0|7776.0|180|18x27.9|kit_shopfront_wide_c_painted|yes|N|Elm
-80,78|shop, 1 fl|-7982.0|7773.5|180|10x27.9|kit_shopfront_wide_25_painted|yes|N|Elm
-80,78|shop, 3 fl|-7968.5|7776.0|180|12.5x27.9|kit_shopfront_corner_k_painted|yes|N|Elm
-80,78|shop, 2 fl|-8031.5|7824.0|0|15x27.9|kit_shopfront_corner_b_k_painted|yes|S|Cherry
-80,78|shop, 2 fl|-8018.0|7824.0|0|12x27.9|kit_shopfront_wide_d_painted|yes|S|Cherry
-80,78|shop, 3 fl|-8006.0|7826.5|0|10x27.9|kit_shopfront_wide_25_painted|yes|S|Cherry
-80,78|shop, 1 fl|-7994.0|7824.0|0|18x27.9|kit_shopfront_wide_c_painted|yes|S|Cherry
-80,78|shop, 1 fl|-7979.75|7829.0|0|7.5x27.9|kit_shopfront_narrow_d_20_painted|yes|S|Cherry
-80,78|shop, 2 fl|-7968.5|7824.0|0|15.5x27.9|kit_shopfront_corner_painted|yes|S|Cherry
-78,78|shop, 1 fl|-7835.25|7824.0|0|9x27.9|kit_shopfront_narrow_d_painted|yes|S|Cherry
-78,78|shop, 2 fl|-7825.5|7826.5|0|9x27.9|kit_shopfront_wide_b_25_painted|yes|S|Cherry
-78,78|shop, 2 fl|-7815.75|7826.5|0|7.5x27.9|kit_shopfront_narrow_25_painted|yes|S|Cherry
-78,78|shop, 3 fl|-7806.0|7824.0|0|12x27.9|kit_shopfront_wide_e_painted|yes|S|Cherry
-78,78|shop, 2 fl|-7794.0|7824.0|0|10x27.9|kit_shopfront_wide_d_painted|yes|S|Cherry
-78,78|shop, 2 fl|-7782.0|7824.0|0|18x27.9|kit_shopfront_wide_c_painted|yes|S|Cherry
-78,78|shop, 2 fl|-7768.5|7824.0|0|12.5x27.9|kit_shopfront_corner_b_painted|yes|S|Cherry
-79,78|library|-7900.8|7821.05|0|30x35.9 (wedge)|oxgate_library_painted|yes|S|Market
-79,78|shop, 2 fl|-7933.0|7776.0|180|15x27.9|kit_shopfront_wide_e_painted|yes|N|Elm
-79,78|shop, 3 fl|-7921.0|7773.5|180|12x27.9|kit_shopfront_wide_25_painted|yes|N|Elm
-79,78|shop, 2 fl|-7909.0|7773.5|180|9x27.9|kit_shopfront_wide_b_25_painted|yes|N|Elm
-79,78|shop, 1 fl|-7929|7800.5|270|10x20|kit_shopfront_narrow_d_20_painted|yes|W|First
-79,78|shop, 2 fl|-7879.75|7824.0|0|9x27.9|kit_shopfront_narrow_c_painted|yes|S|Cherry
-79,78|shop, 2 fl|-7867.0|7824.0|0|12x27.9|kit_shopfront_wide_c_painted|yes|S|Cherry
-79,78|shop, 2 fl|-7871|7799|90|10x20|kit_shopfront_narrow_c_20_painted|yes|E|Second
-78,77|feed store|-7833|7676|180|12x30|kit_shopfront_wide_c_painted|yes|N|Depot
-78,77|feed yard|-7823|7664.5|180|8x20|kit_farm_stand_painted|yes|N|Depot
-78,77|shop, 2 fl|-7813.0|7676.0|180|12x27.9|kit_shopfront_wide_d_painted|yes|N|Depot
-78,77|shop, 1 fl|-7803.25|7671.0|180|9x27.9|kit_shopfront_narrow_d_20_painted|yes|N|Depot
-78,77|shop, 1 fl|-7829|7697.5|270|12x20|kit_shopfront_narrow_d_20_painted|yes|W|Second
-78,77|shop, 3 fl|-7801.55|7729.0|0|12x27.9|kit_shopfront_narrow_b_20_painted|yes|S|Elm
-78,77|shop, 2 fl|-7786.5|7726.5|0|12x27.9|kit_shopfront_wide_b_25_painted|yes|S|Elm
-78,77|shop, 2 fl|-7774.5|7726.5|0|12x27.9|kit_shopfront_wide_25_painted|yes|S|Elm
-78,77|shop, 2 fl|-7764.75|7724.0|0|9x27.9|kit_shopfront_narrow_painted|yes|S|Elm
-78,77|shop, 2 fl|-7771|7700|90|12x20|kit_shopfront_narrow_b_20_painted|yes|E|Third
-78,78|car park, 96|-7800|7779|0|78x35.9|kit_bay_rows_painted|yes|S|Second, Third
```

The car park is laid as piece 6's halves: `kit_bay_rows_painted` x2 and `kit_bay_row_single_12_painted` x4.
54 shops against the drawing's 55; the feed store takes a shop's front as well.

## Streets, alleys and passages

```
way|kind|from|to|made by
Depot Street|street|-8050,7650|-7750,7650|these squares' own sides
Elm Street|street|-8050,7750|-7750,7750|these squares' own sides
Cherry Street|street|-8050,7850|-7750,7850|stands already (Main's squares at z 79)
Water Street|road|-8050,7650|-8050,7850|stands already (col_-5_1)
First Street|street|-7950,7650|-7950,7850|these squares' own sides
Second Street|street|-7850,7650|-7850,7850|these squares' own sides
Third Street|street|-7750,7650|-7750,7850|these squares' own sides
Market Road|way|-8050,7950|-7675,7500|farm_town_link, moved (BEYOND)
alley|6.2 wide|-8043,7700|-7957,7700|paint, 3.8 m off the middle
alley|6.2 wide|-7943,7700|-7857,7700|paint, 3.8 m off the middle
alley|6.2 wide|-8043,7800|-7957,7800|paint, 3.8 m off the middle
alley|6.2 wide|-7843,7800|-7757,7800|paint, 3.8 m off the middle
yard way|5.5 wide|-7943,7794|-7915,7794|paint, from First
yard way|5.5 wide|-7857,7806|-7885,7806|paint, from Second
yard way|3.5 wide|-7843,7705|-7820,7705|paint, from Second
yard way|5 wide|-7757,7706.5|-7790,7706.5|paint, from Third
passage|3.2 wide|-7985.4,7709|-7985.4,7739|paint
passage|3.2 wide|-7970.1,7709|-7970.1,7739|paint
passage|4.5 wide|-7985.8,7809|-7985.8,7839|paint
passage|3 wide|-7874.5,7809|-7874.5,7839|paint
passage|5.3 wide|-7795.2,7714|-7795.2,7739|paint
```

Squares -79,78 and -78,77 need `carry_ways = true`, as Main's -80,79 has.

## Missing

- Paintings: river warehouse, boatyard store, church. `oxgate_church_portico` (not used anywhere yet) is chosen so the brick church does not stand a third time.
- The road's model for the slanted squares, and pavement corners cut to suit.
- Names over the shops: the drawing has none.

## Not checked

Nothing was run in the game: not the traffic at the three corners, not the lights, not `tools/junction_traffic.gd` or `junction_solid.gd`. Try the three corners on their own first.

## The hole in `tools/check_ways.py`

- Lines 940 to 944 fill `listed` from the map's `grid` rows only. `m["cells"]`, where all of Oxgate's squares are, is never read.
- Lines 974 to 981 build `streets` from `listed`; the checks at 1095, 1137, 1138 and 1166, the corner check, B2 and the spawn check follow from it.
- With the cells read in, 8 of 54 checks go red on today's map. One is Oxgate's: `farm_town_link` crosses Cherry at -7967, 7850 with no junction, and that is landed. Many of the others look like the check's own limits, such as streets laid along `row_5_1` on purpose, or squares outside Oxgate. They need sorting before the check can be a gate.
