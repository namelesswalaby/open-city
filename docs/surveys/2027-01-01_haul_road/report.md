# NAM-193 · Step 1 · Haul Road

Generated with tools/make_region.py and tools/haul_road.py on nam-193/haul-road.
The saved map and the generated map give 8,168.3 m and 6,861.8 m from the mill
at (7150,6350) to the eastern 7950 slip mouth (581.7,7950). That saves 1,306.5 m.

## Limit of the work

Haul Road leaves row_5_2 at (1850,7950), crosses the fields diagonally and
meets the mill at (7150,6350). South Mill Road runs to the street at (7150,5650).
The three north fields run from the truck road at z=4750 to the diagonal.
The two southern fields run to z=9550. At x=5150 the old 7950 road now has
a shared place. The 210 m bend returns to row_6_2 at (4750,9550).

I removed row_4_2 between x=1550 and 6350 and row_5_2 between x=1850 and 4750.
The western ends keep the motorway approaches and the connection at x=1550.
The eastern ends keep access to the remaining grid for the later hill road.
The southern return replaces row_6_2 east of 4750 and the tails of the old
columns at 3150, 4750, 6350, 7950 and 9550. The last two end at the 7950 road.
The old outer corner now turns at (9350,7950) into the 9550 column at z=7750.
Its 200 m arc carries the wide paving to the next junction at z=6350.
The west loop, quarry turn, quarry hill road, half-mile link and country north
of the truck road are outside this step. The Road Stop and town streets stay put.

## Paving and land

Haul Road and the retained fast rows use 20 m/s, 4.25 m lanes and 1.5 m shoulders.
The fields and mill access use 14 m/s and 3.5 m lanes with the country shoulder.
The two haul bends are 190 m. Survey indices keep the intermediate chords out
of the junction list. Maximum turn 2.25°, minimum measured radius 189.99 m.
The checker found 0.535 m maximum offset from the draft and 1.82% maximum
place-to-place grade on the new roads. The existing domes supply the heights.
I eased six grid heights by at most 0.4 m at three junctions after the game
showed short grades of 6.58%, 6.98% and 7.42% at the edge of a side arm.
The country rules cover the changed fields and former road beds, with the
town exclusions retained. The game uses the paving edges to keep scatter out.
The searches found no named consumers of the removed stretches outside the
generator. The old map's buildings, homes, streets and full rail profile match.

## Checks
The new check failed on region_before.json, passed on region.json and caught
all eight faults. The full rail profile is identical. The four crossings at
(4750,2782), (5149,3150), (6350,4256) and (6887,4750) each have 6.40 m
clearance. The new work lies south of the line.
The quick section passed both times with K1, S2, D2 and A1 owed.
Full section R2 failed at (4650,3150) and (6350,4750) on both maps.
R3 found no local faults. The solo junction test also reports no guest.
Both imports exited 0. Solo load counted 311 fixed and 77 roaming in the city
and 66 fixed and 29 roaming on the final region run. Godot logged a macOS certificate
error. The initial runs also logged write errors for the cache and log file.
The revised launcher uses a scratch log and --bake=off.
WAY_SMOOTH and FOREST_STREETS passed. The game's 1 m scan peaked at 4.61%
on Haul Road and 5.23% across the twelve affected ways, on the 7950 bridge.
Both vehicles reached all 28 destinations. Traffic used South Mill and Haul.
One eastbound truck run stopped for 20 s. The traffic rerun reached the pin.
The 4750 right turn put 8 Steady and 9 Careful wheel samples off the paving.
At 2.9 m/s a scripted 7.5 m steering arc cleared it with zero off-paving samples.
The same map-wide failures remain in WAYS (corners [4,-6] and [4,-5]),
EARTH (Branches and North Arrivals) and RAMPS (54 of 60).
Nine matched cameras in views.json. Commands and verdicts in checks.txt.
