# West Ox: the ground and the roads, to plan the lots on (NAM-92)

**In the game since 0.1.1084** (Windows 824): the ground, the levee, the sloughs and the roads. The four-lane bridge came after (NAM-174). `python3 tools/make_west_ox.py` checks what the map holds. No building of the town is placed yet.

Everything is written by `tools/make_west_ox.py` into `mods/base/maps/region.json`, read from `west_ox_v4.webp` at 2.93 m to its dot: dot (250, 613) is (-9650, 7950). `python3 tools/make_west_ox.py --audit` prints every part. **Lay out lots, buildings, the trailer court, Toad Hop and FOB Toadhop on this. Move no road.**

A square `[i, j]` is 100 m, its middle at (100i, 100j). A street runs along squares' edges: line `i` is at x = 100i - 50, line `j` at z = 100j - 50. +x is east, +z is south.

| Part | Where |
|---|---|
| Main Street | z 7950, from the bridge (x -8450 to -8050) west to the west road, x -9650; four lanes all the way; the bridge and its ends (x -8550 to -8050) are the way `west_ox_bridge` |
| West road (the town's west edge) | x -9650, z 7450 to 8450; winding country roads go on from both ends |
| Streets east and west | z 7550 (x -9250 to -8850); z 7650, 7750, 7850, 8050, 8150, 8250 (x -9550 to -8850); z 8350 (x -9650 to -8850); z 8450 (x -9350 to -9050) |
| Streets north and south | x -9550, -9450 (z 7650 to 8350); x -9350 (z 7650 to 8450); x -9250, -9150, -9050 (z 7550 to 8450); x -8950, -8850 (z 7550 to 8350) |
| Levee | round the north, east and south, its top 14 m wide at 29.2 m; east side about x -8790, north about z 7430 to 7490, south about z 8430 to 8546; the Levee Trail on it, no cars |
| Trailer court | the land inside the levee's north-west corner, north of z 7650 and west of x -9250: no street in it |
| Open grass | the south-west corner, south of z 8350 and west of x -9350 |
| Sloughs | north, east and south of the levee; nothing is built in them |
| Toad Hop | the lanes `west_ox_lane_toad_hop` and `west_ox_lane_toad_hop_row`, about (-8780, 9440) to (-8650, 9525) |
| FOB Toadhop | west of the west road, its east gate at the west end of Main Street; no road is drawn inside it, nor along the wall |

## Where the picture and the words differ

Mr. Scott's rule: the words for the bridge, the picture for the layout. Each is walaby's to overrule.

1. **The bridge**: four lanes (words), since NAM-174. The steel needed no new model: it was always 14 m from kerb to kerb.
2. **The checkpoint**: one (words), not the picture's two pads.
3. **The FOB** stands beside the west road and Main Street ends at its gate (picture), not astride the road.
4. **The levee trail** crosses Main Street at the road's own height, and does not go round the bridgehead (picture).
5. **No patrol road** in the cleared strip (picture).
6. **The towers** stand closer together at the FOB (picture).
7. **Toad Hop** has about seven houses on a T of lanes. The south road runs on past it in the picture; here it ends in the fields, as the land there does not go on to another town.
8. **Homesteads** also in the south-central fields (picture).
9. **From the picture alone**: the church or hall in the third column south of the strip, the grass corner, three decks on the levee's eastern half, ten barracks in the FOB's north-west, helipad south-east, motor pool south-west.

Two roads had bridges into the west that the plan's "one bridge" does away with: Bottom Road and the north mile road now end at the river road, x -8050. A third, the west road's own bridge at z 5600, goes too, and that road ends at z 4750. **No card named that third one**: it is a choice to confirm.
