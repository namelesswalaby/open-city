# Oxgate's slice, in full

walaby, 2026-12-21: "I said lets prepare oxgate as a vertical slice literally twelve hours ago, and somehow we still dont have a development plan." This is the plan for the slice: from Gully's down the highway to the corner, down Main Street to the river, over it, and down to the park. About 2 km. **Nothing on it is dug or built until he says so.** [The layout](oxgate_master_plan.md) shows where it sits in the whole town.

`python tools/plan_oxgate_slice.py --draw` draws it and checks it (`PLAN_SLICE: PASS`).

## 1. The highway strip

![The strip](../../art/map/oxgate_slice_strip.png)

Five lanes with a flush turning lane, lights hung over the road, Oxgate Motors and Gully's lit after dark. The buildings and lots are in the game now. The corner's own drawing, with cars and a bus turning, is [here](../../art/map/oxgate_corner_b.png).

## 2. Main Street

**151 fronts.** Every one has a door you walk in by. 146 are open for business, 5 are to let, and 45 have something to do inside. [The full list](oxgate_slice_fronts.md) has each one's number, name, trade, hours and building.

![Sheet 1](../../art/map/oxgate_slice_main_1.png)
![Sheet 2](../../art/map/oxgate_slice_main_2.png)
![Sheet 3](../../art/map/oxgate_slice_main_3.png)
![Sheet 4](../../art/map/oxgate_slice_main_4.png)

**The street**: 14 m between kerbs, a lane each way, parking both sides, no raised middle. Lights at the highway, College Avenue, Mill, Fourth, Second and Water Street. 45 lamps, 116 trees in pits at the kerb, 15 hydrants, 8 bus stops. 220 parking bays, with at most 73 cars stood in them: about 900 parked cars once brought the crossroads to 11 frames a second.

**If Main is blocked** by the river, go south on Water Street, east on Court Street and north on First Street, back to Main: about 300 m (Codex's route). Those stretches are built with the first two blocks from the river.

**What you can do**

| | Places | In the game today |
|---|---|---|
| Order, sit, eat | 19 | at Gully's only; the script is made to serve any diner |
| Try on clothes | 9 | at home, by the wardrobe; a fitting room uses the same thing |
| Change your hair | 2 | the same |
| Drink at a bar | 10 | pubs have hours and people, but sell nothing; the drink is new |
| The bank | 1 | yes, in another building: an account, or a hold-up |
| A film, an arcade cabinet, a guitar to play, the factory museum | 4 | new, one each |

**A day on it**

| | |
|---|---|
| 5 in the morning | Two bakers and the bait shop are lit. Men wait outside Day Labor |
| 8 | Shutters go up. The Beepis shift ends and Mill Street Doughnuts fills. Students cross at College Avenue |
| Noon | The courthouse empties onto the green and into the Courthouse Cafe |
| 3 | School is out: the arcade, the skate shop, the candy counter |
| 6 | The shops shut. The first show at the Oxgate. Bands carry amps into the Rehearsal Rooms |
| 10 at night | 42 places are open, at least one in every block |
| 11 | The taverns shut. Bail Bonds, the copy shop and Donut Robot never shut |
| When a train stops | Everyone waits. The Red Signal is half-price until it moves, and Crossing Coffee sells through a window |
| In rain | People go in at the doors, and the bandstand and the bridge keep them dry |

## 3. The river at Main

![The river at Main](../../art/map/oxgate_slice_river.png)

The town stays up at 29 m and the river is 28 m below it. The park is cut out of the gorge's side: 80 m of flat ground by the water, 760 m long. Two roads run down to it, one each way from Main, so you can drive down one and up the other. A stair of 158 steps comes straight down beside the bridge. There is a boat ramp, a river walk, a bandshell and a picnic shelter.

## What has to be made

| | Made of | Who | Commits |
|---|---|---|---|
| **A. The strip** | the road from Elm to Court with the look of item 787; the corner and its lights; Motors' and Gully's fronts and driveways (788); traffic's turns (782, 783) | PC the first two, Macs the others | 4 |
| **B. Shop fronts** | three wide, two narrow, and the two corners the other way round. Six kinds stand ready; with only those the same front would stand beside itself | PC | 7 |
| **C. Main Street** | 15 blocks, both sides at once, from the highway to the river | PC | 15 |
| **D. Inside** | hours for the new trades, meals anywhere, clothes and hair in a shop, a drink, the bank, and the four new things | Macs | 9 |
| **E. The river** | the gorge, the bridge, the park and its bank, the two roads, the stair and the ramp, the planting and buildings, boats | PC, Macs the boats | 7 |
| **F. The whole route** | driven and walked on a wet night, filmed, and put right | everyone | 1 |

**43 commits.** A comes first. Then the first block of C, on its own, with its frame time measured and its picture shown before a second is started. After that B, C, D and E can run at once, since none touches another's files.

Everything else on the street exists: the theatre, the ten-floor bank, Beepis's offices, the courthouse, the point building, the houses, the signal tower, the bandshell, the shelter and the boat ramp.

**What it costs to draw.** The fronts within 200 m of the busiest spot are 827 surfaces and 190,000 triangles. Gully's on a wet night draws about 1,500 calls, against a limit of 4,150. The backs of the blocks, people, cars and shadows come on top, which is why the first block is measured alone.

## What this changes from the drawings he signed

- **Shop widths** are the models' own (7.5, 12 and 15 m), so rows can be built. The number of floors changes with them on some fronts.
- **Trees on Main.** The signed drawing has none. These stand in pits at the kerb and leave 2.2 m of pavement.
- **The point building** at Market Road takes the end of one alley.
- **The shops west of the green** had three doors facing it at Main's end. One corner shop stands there now, with its door on the corner.
- **Three blocks of houses** south of Main, between the big old houses and the highway, were on no drawing. So was the yard by the railroad with the signal tower.
- **The riverside park is low**, by the water. The signed one was level with Water Street.

## Not checked

- **Nothing has been built, driven or seen in the game.** Every number is from the drawing and the models.
- Cutting the park needs finer ground than the map's 100 m squares. The game's earthworks do that elsewhere; it has not been tried here, 28 m deep.
- With only this piece dug, the river is a still pool, closed at both ends, until the rest of it is dug.
- Whether the shutters and shopkeepers of today's shops work on these buildings without changes.
- There is no way down to the park on foot without steps, except along the road, which is steep for a wheelchair. Parking at the bottom is level.
- The backs of the blocks follow the signed drawings and have no names yet.
- The clearances for hydrants, bus stops and crossings are this plan's, not read from a code.
- The names are proposals.
