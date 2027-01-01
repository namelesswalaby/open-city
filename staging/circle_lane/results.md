# The Circle's lane: results for the landing

Run on a Mac, headless, on nam-125/circle-lane-1130 at 29e783eac (Eastfield Row, 25a3fe7cd, with the lane). The records live on that Mac. Nothing was run on the later main.

| check | result | run | its made fault | run |
|---|---|---|---|---|
| load | LOAD fixed=311 roaming=77, PASS | 205b83f10e | | |
| tools/check_circle.py | CIRCLE: PASS | 93716e1ee4 | --break=bays: CIRCLE: FAIL (1) | 465cdfe583 |
| tools/forest_streets.tscn | FOREST_STREETS: PASS | da80ea4a83 | --streets-break: FAIL (2) | e39853d5a9 |
| tools/rail_scrape.tscn, motorway, ring_bend, median, ring_median | RAIL_SCRAPE: PASS | 9a00964d12 | --scrape-break=seams: FAIL on all four | 578327ed0e |
| the same, ramp, ramp_corner, ramp_mouth | RAIL_SCRAPE: PASS | bc6ffac85e | not run | |
| the same, motorway_bridge, highway_bridge, kerb_rail | RAIL_SCRAPE: PASS | 9a0b519079 | not run | |
| --tighten | RED as before: TIGHTEN: FAIL (1315): pavement 89, water 0, rail 1166, junction counts 60. The brief gives main as 1673 and expected about 1497 | b39a661f93 | not run | |
| tools/real_map.py | REALMAP: PASS, 6437 squares, 0 faults | 745d1fbaf5 | not run | |

real_map first gave 812 faults (run 75c9bad583): this folder's import of the painted models was out of date, and the faults were its warnings. After a clean import it passed, with no change to the files. The other runs in the table were made before the clean import.

region.json against Eastfield Row's: only circle (run, bays), axis_west, axis_south, avenue_north_west and avenue_south_west (run) differ.

Test drive, a script that is not kept: a sedan moved along both Circle lanes and both turns of Axis West at 8 m/s, base:region. Before: it touches the shop at (-326.46, -458.00), CIRCLE_LOOK: FAIL. After: nothing touched, least gap 1.232 m, CIRCLE_LOOK: PASS.

Pictures, same cameras: 1before is 0.1.1129, 2after is the lane. Their corner shows 0.1.1130, the number it had then. entry.md is the DEVLOG text, with the verdicts as verdicts.py placeholders.
