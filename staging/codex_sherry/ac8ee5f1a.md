## MEND — The quarry rim has new pits and spikes

`core/earthworks.gd:401–411`

The two crossing tests disagree when the path turns exactly on a sloping edge. I reproduced the tile arithmetic with 32-bit map coordinates and compared it with an independent whole-polygon count. I found **12 wrong answers at eight distinct ground corners**.

At the quarry, the edge from `(7790, 5290)` to `(7840, 5370)` crosses exactly at `(7800, 5306)`. The code reverses which of the two neighbouring corners receives the cut.

| Corner | Correct height | Calculated height |
|---|---:|---:|
| `(7798, 5306)` | 60.63 m | 64.54 m |
| `(7802, 5306)` | 64.96 m | 60.80 m |
| `(7598, 5756)` | 65.69 m | 64.51 m |
| `(7602, 5756)` | 64.27 m | 65.41 m |

These calculations exclude ground noise. The picture and solid share the affected height grid.

After mending, check all four corners against the whole polygon and cast rays onto the quarry rim.

## MEND — E10 misses the production fault

`tools/earth.gd:360–381,390` and `core/earthworks.gd:137–139`

The game subtracts two stored corners to obtain the square's width. E10 supplies `100.02` directly.

At the quarry these give widths of `100.01953125` and `100.01999664` m. The test moves the middle of the tile from `7800` to `7800.0002327`, avoiding the exact crossing that breaks the game.

My replay of **8,065,701 comparisons** found zero wrong answers with E10's rectangles and 12 with the production rectangles, excluding points within 1 mm of an edge.

After mending, use the game's rectangle construction in E10. Confirm that the landed code fails before fixing the crossing rule, then require zero disagreements.

## MEND — Two of the fourteen named places are never tested

`tools/earth.gd:54–56,386–393` and `DEVLOG.md:85703`

I checked all 14 coordinates against the committed map's 119 level bounds. Neither `(-2248, 5606)` nor `(-1874, 6248)` enters any of them.

The remaining 12 coordinates produce 96 comparisons because several levels overlap. The verdict accepts 12 comparisons, and one coordinate alone produces 15.

After mending, count distinct named coordinates tested. Supply the missing geometry as a fixture or explicitly report those two places as unavailable. Removing any required coordinate should fail the check.

## MEND — One reported lake correction is itself wrong

`core/earthworks.gd:406–411` and `DEVLOG.md:85700–85701`

At `(-8702, 10060)` the nearest lake edge is 2 m away, and the point is outside. The production tile calculation puts it inside. With the DEVLOG's 20 m reference land, the 66 m face applies a cut of **6.48 cm**. That accounts for the reported 6 cm change.

The committed map also contains 34 earthworks, compared with the 28 reported in the verification.

After mending, require zero lake cut at this coordinate and repeat the comparison against the committed map.

## NOTE — The cost check leaves out the repeated plan work

`core/earthworks.gd:283–333,259–260`, `core/square.gd:1492–1517`, `tools/earth.gd:419–425`

Each affected level adds 625 tile edge lists and 625 side entries. Across the nine squares copied for a heights job centred on `(9500, -400)`, I counted 188 affected levels and **117,500 tile edge lists**, only 3,463 containing an edge.

E9 measures the job after its snapshot has already been made. The DEVLOG itself reports a worst main-thread plan of 54.9 ms, over three 60 Hz frames.

After mending, measure cold planning and repeated snapshot copying separately, including the busiest nine-square neighbourhood.

## NOTE — The guest claim exceeds the check

`DEVLOG.md:85708`, `tools/earth.gd:280–317`, `tools/heights.gd:51–69`

E7 compares 200 places after rereading JSON in the same process and three squares on another thread. HEIGHTS also compares local threads. Neither establishes agreement between two machines.

After mending, compare the same terrain grid on a host and guest, including the exact crossings above.

## CHECKED — The main 22 m lake pit

`core/earthworks.gd:300–332,386–419` and `mods/base/maps/region.json:19`

At `(-6502, 10004)` I measured 77.115 m to the lake edge, beyond its 66 m face. Both the production tile calculation and the independent polygon count return outside. The lake cut contributes zero there, consistent with the principal repair.

After mending the crossing rule, retain this coordinate as a regression check.

## NOT CHECKED

- Live rendering, collision rays, walking, swimming or vehicle movement.
- Actual host and guest sessions or cross-platform results.
- Runtime timings, memory consumption and cache rebuilding.
- Uncommitted maps or work on other branches.

All measurements above came from the specified commit and read-only arithmetic. No game or editor was started.
