# Road audit · page 1 of 2

**Fix the signal at Main and the mile road in Oxgate first.** At (−4850, 7950) all four approaches get green together. The game tests key numbers for north–south. The four neighbouring points have generated keys, so every approach gets the same phase. This is a code finding, confirmed against the map. The traffic script can let straight traffic continue at speed.

Measured across **8,549 stretches**. The CSV has 10,029 rows outside current work and 3,541 marked in flight. Rows count observations. One change to a road type can settle hundreds. Coordinates are metres east and south. Severity is inferred from play impact, from 1 for a small design difference to 5 for a direct conflict.

## Mending order

| Priority | What a player may notice | Suggested change and files |
|---|---|---|
| 5 | Oxgate signal above. A second phase conflict at (−8050, 7950) is in the West Ox bridge work. | Use actual directions and test opposing pairs in core/city.gd. Check the overrides in tools/make_oxgate_east.py. |
| 5–4 | 129 fast junctions with no waiting rule. 54 have four or more arms. At (6350, 4750) five arms meet. | Decide which road has priority, then mark it. Change ranks in tools/make_region.py and waiting rules in core/square.gd. |
| 4 | 485 views cut short, 285 on motorways. 784 sharp changes and 108 steep stretches. The ring near (208, −3394) is especially sensitive to ground roll. | Verify heights in game first. Smooth the road profile across several places in tools/make_region.py and core/ways.gd. Check the join at (−6330, −7391) where the old highway pulls the mill link sideways in height. |
| 4–2 | 92 narrow angles, 22 junctions with over four arms, 15 inside bends. The diagonal avenues repeatedly cross four street arms. 15 short approaches and 16 offsets. | Review the busiest approaches together in tools/make_region.py and core/junctions.gd. At (−750, −950) four lanes become two with no taper. Review all 13 width steps there and at bridge ends. |
| 4–2 | 299 tight local radii and 291 sharp changes of heading often describe the same bend. At (7965, −7650) two chords over 100 m meet at 14.8°. Also 9 reversals and 2 short gaps between bends of the same hand. | Smooth the long chords in tools/make_region.py. Review slower local lanes in tools/make_oxgate_south.py and tools/make_oxgate_streets.py. See out/hard_corners.md for the earlier survey. |
| 4–2 | 50 stretches at 20 m/s near built streets. 225 other speed comparisons include many small differences. 3 country sight lines and 8 bend views have potential obstructions. | Set town speeds in tools/make_region.py. Check the dry wall near (4750, −3612) and hedge near (−8050, −6450) before clearing vegetation in core/square.gd. |
| 3–2 | 49 steep banks, including the old highway. 4 unexplained ends. The mill scene has internal roads but its square has no graph frontage. | Check banks and add protection where needed in mods/base/ways/ways_look.json. Check the old highway end and the mill approach in tools/make_region.py and mods/base/blocks/mill_falls.tscn. |
| 2–1 | 1054 junctions with waiting rules and no automatic sign found. 189 warning candidates. 4,165 stretches use a 0.3 m shoulder. The motorway lane is 3.5 m against 3.66 m. | Add signs where needed in core/junctions.gd and core/ways.gd. Check the shared look and lane settings before widening roads. |

## Road audit · page 2 of 2

**How it was checked.** The merged graph includes ways, both lists of grid roads and block streets. The survey measured 6,218 vertices and 194,330 profile intervals, including loop extensions. The 1,463 junction records in JSON show each arrival, its waiting rule, signal phase and crossing look. Measured counts by rule are 40 signals, 547 all stop, 146 mixed stop, 441 yield and through, and 289 with no control. The game uses rank before pavement. Painted crossings and sign slots do not establish a post.

**Ten highest rows checked by hand.** Compared the four adjacent points for each junction with the run records, traffic flags, ranks, the signal list and the game's phase or waiting rule. All arrivals have traffic enabled, rank 1 and 20 m/s. The first has four generated neighbours. The next two are shared off-grid places. The last seven are grid corners. All nine uncontrolled results stand.

| ID | Location | Result |
|---|---|---|
| B00001 | -4850, 7950 | All four on phase 1 |
| B00002 | 4750, -3612 | No signal, stop or yield |
| B00003 | 4750, 3217.6 | No signal, stop or yield |
| B00004 | -6450, -1650 | No signal, stop or yield |
| B00005 | -8050, -1650 | No signal, stop or yield |
| B00006 | -4850, -3250 | No signal, stop or yield |
| B00007 | -6450, -3250 | No signal, stop or yield |
| B00008 | -8050, -3250 | No signal, stop or yield |
| B00009 | -3250, -4850 | No signal, stop or yield |
| B00010 | -4850, -4850 | No signal, stop or yield |

**Checks and exclusions.** Made faults and clear cases include a raised and flat road, a wall in and out of the view, a crossing and a miss, parallel and intersecting lines, tight and straight bends, and a pavement change at grid corner [0,0]. Checked the three-phase crossing at [−6,−8], the raised deck on col_6_2_bridge and the equal-rank open crossing at [72,55]. The full tests are in tools/road_audit.py.

- Removed listed bend vertices from radius and kink results. The ring crest estimates at places 41, 52, 90, 236 and 249 depend on roll. Without roll, place 41 and both neighbours sit at 9.2 m. Places 90 and 249 are ramp joins. The 22.9% mill-link peak is a short inferred change where two ways shape the same ground.
- Removed the two factories' centre pins as access alarms. Their gates meet row_-5_1 and row_0_1 or col_-4_2. Pond School uses its adjoining car park. Withy Lane has a gravel turn, Oat Street serves a lot, North Arrivals has a loop and the lake ramp serves parking. The survey checked 1,838 cells and 14 map places and homes. The JSON includes contact evidence. Eight rail crossings were over the road with more than 5 m separation. No ungated level crossing, direct motorway lot, unjoined same-level crossing or parallel overlap passed the screens.
- The road-junction worker reported 86 block-ground overlaps and 56 junction faults in tighten_2027-01-01.txt. Their check_ways result was 69 and 66 m at [4,−6] and [4,−5] against 120 m. They found 58 of 60 ramps failing check_ramps. Their seven Oxgate decks have solid rails. Seven nearby bank gaps at 15 m with 2–3 m falls are separate from the decks. The log records an approach gap at (−8044, 7954). Oxgate street trees have been mended. West Ox, its bridge, the Circle and shop corner, Mega Mart entrance, Road Stop exit and ramps are marked in flight.

**Limits.** Read explicit heights and ground rules. Estimated roll, earthwork faces, street easing and ranked road blending. Tested 837 country sight triangles and 1630 bend locations against estimated trunks, hedge pieces and boxes. No engine run, model inspection, traffic volumes, driving tests, individual building pads, full perimeter forest or private drive verification. Sight and rail decisions need a visual check. See out/road_audit_sources.md for the comparisons and their limits.
