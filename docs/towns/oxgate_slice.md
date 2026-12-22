# Oxgate's slice, in full

walaby, 2026-12-21: "I said lets prepare oxgate as a vertical slice literally twelve hours ago, and somehow we still dont have a development plan." This is the plan for the slice: from Gully's down the highway to the corner, down Main Street to the river, over it, and down to the park. About 2 km. **Nothing on it is dug or built until he says so.** [The layout](oxgate_master_plan.md) shows where it sits in the whole town.

`python tools/plan_oxgate_slice.py --draw` draws it and checks it (`PLAN_SLICE: PASS`).

![The whole stretch](../../art/map/oxgate_slice_map.png)

## 1. The highway strip

![The strip](../../art/map/oxgate_slice_strip.png)

Five lanes with a flush turning lane, lights hung over the road, Oxgate Motors and Gully's lit after dark. The buildings and lots are in the game now. The four lots at Main are entered from the side streets, so a turning car never stops the highway at its lights. The corner's own drawing, with cars and a bus turning, is [here](../../art/map/oxgate_corner_b.png).

## 2. Main Street

**150 fronts on Main, and 47 more on the streets behind it.** Every one has a door you walk in by. On Main 145 are open for business, 5 are to let, and 45 have something to do inside. [The full list](oxgate_slice_fronts.md) has each one's number, name, trade, hours and building.

![Sheet 1](../../art/map/oxgate_slice_main_1.png)
![Sheet 2](../../art/map/oxgate_slice_main_2.png)
![Sheet 3](../../art/map/oxgate_slice_main_3.png)
![Sheet 4](../../art/map/oxgate_slice_main_4.png)

![The back streets](../../art/map/oxgate_slice_back.png)

**The back streets.** Cherry and Court run a block either side of Main. The shops there are the ones the town needs and Main's rents push out: a butcher, a piano tuner, the Beepis union hall, a diner for the second shift, a free kitchen. Six face the courthouse green and live off it: suits by the hour, a sketch artist, character witnesses.

**The street**: 14 m between kerbs, a lane each way, parking both sides, no raised middle. Lights at the highway, College Avenue, Mill, Fourth, Second and Water Street. 45 lamps, 115 trees in pits at the kerb, 16 hydrants, 8 bus stops. 217 parking bays, with at most 72 cars stood in them: about 900 parked cars once brought the crossroads to 11 frames a second.

**If Main is blocked** by the river, go south on Water Street, east on Court Street and north on First Street, back to Main: about 300 m (Codex's route). Those stretches are built with the first two blocks from the river.

**Parking lots.** walaby, 2026-12-22: "really bud no parking lots".

![The parking lots from above](../../art/map/oxgate_slice_lots.png)

Ten lots, 1,010 spaces, each entered from a side street. None is on Main and none faces the green, as he signed downtown. No open door on Main is more than 202 m on foot at noon from a space a stranger may take, not counting the grocery's own lot or the county's. When a train is across Main it is 236 m, without crossing the rails. Every place that draws a crowd has its own.

| Lot | Spaces | Accessible | Who parks there | |
|---|---|---|---|---|
| Second Street | 92 | 4 | anyone; the theatre's crowd at night | signed |
| Market | 92 | 4 | anyone; wedding guests at Mendez Hall | signed |
| Fifth Street Building | 92 | 4 | half its tenants' by day, half anyone's; all anyone's after six | signed |
| County | 92 | 4 | jurors, court staff, jail visitors; the church on Sundays | signed |
| Arena | 320 | 8 | anyone; a game or a concert, empty otherwise | signed |
| Mill Street | 84 | 4 | anyone; shift change at Beepis | signed, 8 m shorter |
| Grocery | 29 | 2 | the grocery's customers | signed, 8 m shorter |
| College Avenue | 25 | 1 | anyone; students, mostly. One row off the alley, behind the student houses | new |
| Eighth Street | 92 | 4 | anyone; students, and their visitors | new |
| Eleventh Street | 92 | 4 | anyone; the shops at the highway end | new |

- **Apartments** have a row of 25 spaces each off the alley: 100 in all, for 86 apartments. Two of the buildings face Main. Behind the strip, where he signed flats, there is one long building on the south side and five big old houses cut into flats on the north. The big old houses have their carriage houses; the duplexes and fourplexes have spaces off the alley.
- **By the highway**, the strip's own lots are in the game now.
- **Cars**: at most 141 stand in the ten lots, so they look used without filling up. More would slow the game.
- The lamps are already made. Accessible spaces follow the [2010 ADA Standards](https://archive.ada.gov/regs2010/2010ADAStandards/2010ADAStandards.pdf), table 208.2.

**The courthouse.** walaby, 2026-12-22: "you're still overlooking oh idk courthouse parking".

![The courthouse and what faces it](../../art/map/oxgate_slice_court.png)

- Sixteen head-in bays on the green's side of Court Street, two of them accessible and one the sheriff's. Thirty more at the kerbs of Fourth and Fifth. Then the county lot, 131 m from the steps.
- You walk in by a door on any of its four sides, through to the rotunda under the clock tower, past the clerk's counters.
- Across Court Street are the county building, whose lobby you can walk into, and the jail behind it, which is shut. Prisoners come and go by a garage door on the alley.
- Next to that is the police station, the one the game already has, with its yard and patrol cars.
- A hot dog cart stands by the steps from eleven to two, when the court lets out for lunch.

**The railroad.** A freight train comes up from the south, stops at the signal tower's red light with its cars across Main, waits 75 seconds, and goes on. Later it comes back the same way, because the line north isn't laid until a later stretch. The crossing has gates, flashing lights and a bell. Cars and people wait, or a player doesn't. The track crosses one farm road south of town, and that crossing gets gates too.

**The bus** runs Main from end to end and stops eight times. At the river it goes round by Water, Court and First. At the highway it goes round by University Avenue and Twelfth.

**Beside Main.** Three big buildings stand just off it and are seen from it, so they are built with it: Old Main at the head of College Avenue, the arena with its plaza and lot, and the county building. All three are made, and you can walk into each. Past Cherry, University Avenue and Court Street it is open ground until later stretches.

**Who owns what.** walaby, 2026-12-22: "its not uncommon for a bank to own a building and only take a floor or two then rent the rest out."

- **The bank owns the whole north side of Main between Third and Fourth**: its own ten floors, and the six small shops beside it, which pay it rent.
- **A real estate company owns the Fifth Street Building**, eight floors facing the courthouse, on the next block. It is a 1920s office block that is already made and stood nowhere on Main. You can walk into its lobby and the shop on its corner.
- Upstairs is shut in both. A board in the lobby says who is there, and the elevator answers when you press it.

| Floor | Oxgate First National | Floor | The Fifth Street Building |
|---|---|---|---|
| 10 | The law firm the bank uses | 8 | An architect, for the light |
| 9 | To let | 7 | To let |
| 8 | The hospital's billing office | 6 | An insurance company's claims desk |
| 7 | A title company | 5 | Court reporters, and a translator |
| 5-6 | Beepis: payroll, and complaints | 4 | The lawyers on the other side |
| 4 | Larson, Tanner & Beckman, accountants | 3 | Lawyers |
| 3 | Stockbrokers | 2 | Aldridge Properties, the owner |
| 1-2 | The bank | 1 | The lobby, and the Campaign Office on the corner |

**Where people live.** walaby, 2026-12-22: "I also saw only single family homes, no duplexes, four tops, or even apartment buildings." Main's south side has 84 homes in 18 buildings between the railroad and the strip. Six hold one family.

| | Buildings | Homes | Model |
|---|---|---|---|
| Big old house, one family | 5 | 5 | made |
| Big old house cut into student flats | 5 | 20 | made |
| Foursquare, one family | 1 | 1 | made |
| Duplex | 2 | 4 | made, for another town |
| Fourplex | 3 | 12 | **to be made** |
| Apartment building, three floors | 2 | 42 | both made |

The apartment buildings' stair halls are open; the homes above are shut. Mendez Apartments, on the north side, lets them.

**What you can do**

| | Places | In the game today |
|---|---|---|
| Order, sit, eat | 26, and the hot dog cart | at Gully's only; the script is made to serve any diner |
| Try on clothes | 10 | at home, by the wardrobe; a fitting room uses the same thing |
| Change your hair | 2 | the same |
| Drink at a bar | 12 | pubs have hours and people, but sell nothing; the drink is new |
| The bank | 1 | yes, in another building: an account, or a hold-up |
| A film, an arcade cabinet, a guitar to play, the factory museum | 4 | new, one each |

**A day on it**

| | |
|---|---|
| 5 in the morning | Two bakers and the bait shop are lit. Men wait outside Day Labor |
| 8 | Shutters go up. The Beepis shift ends and Mill Street Doughnuts fills. Students cross at College Avenue |
| Noon | The courthouse empties onto the green, into the Courthouse Cafe and the Hung Jury, and round the hot dog cart |
| 3 | School is out: the arcade, the skate shop, the candy counter |
| 6 | The shops shut. The first show at the Oxgate. Bands carry amps into the Rehearsal Rooms |
| 10 at night | 42 places are open, at least one in every block |
| 11 | The taverns shut. Bail Bonds, the copy shop and Donut Robot never shut |
| When a train stops | Everyone waits. The Red Signal is half-price until it moves, and Crossing Coffee sells through a window |
| In rain | People go in at the doors, and the bandshell and the bridge keep them dry |

## 3. The river at Main

![The river at Main](../../art/map/oxgate_slice_river.png)

The town stays up at 29 m and the river is 28 m below it. The park is cut out of the gorge's side: 80 m of flat ground by the water, 760 m long. Two roads run down to it, one each way from Main, so you can drive down one and up the other. A stair of 158 steps comes straight down beside the bridge. A lift goes from the bridge's pavement to the same place, for anyone who can't take the stair. There is a boat ramp, a river walk that steps round one of the bridge's piers, a bandshell and a picnic shelter. Two motorboats are tied to the dock, there to take. Lamps line the walk and the bridge, and 18 cars and 7 boat trailers can park on the landing. Water Street has a walk along the top with a rail, benches and the view.

**Over the bridge** the road goes on to the farms, as it does now. Seven houses stand along it, with the town limit sign. They stood where Main's first two blocks go, and were moved over to make room.

## What has to be made

| | Made of | Who | Commits |
|---|---|---|---|
| **A. The strip** | the road from Elm to Court with the look of item 787; the corner and its lights; Motors' and Gully's fronts and driveways (788); the side-street driveways; traffic's turns (782, 783) | PC the first, Macs the turns | 5 |
| **B. Models** | five shop fronts, the two corners the other way round, the fourplex; the track with its gates, lights and bell; the engine and freight cars; the hot dog cart | PC | 12 |
| **C. Main Street** | first, the seven houses in the way are moved to the west road, on the ground as it is now; then 15 blocks, both sides at once, from the highway to the river, each with the shops, homes or parking behind it; then the county building with the police station, the arena, and Old Main | PC | 19 |
| **D. Inside** | hours for the new trades, meals anywhere, clothes and hair in a shop, a drink, the bank, the four new things, the office lobbies' boards and elevators; the bus's route | Macs | 11 |
| **E. The river** | the gorge, the bridge, the park and its bank, the two roads, the stair and the ramp, the lift, the planting and buildings, boats | PC, Macs the boats and the lift | 8 |
| **F. The railroad** | the track from the map's south edge, and its two crossings; the freight train and its stop; cars and people waiting at the gates | PC the track, Macs the rest | 3 |
| **G. The whole route** | driven and walked on a wet night, filmed, and put right | everyone | 1 |

**59 commits.** A comes first. Then the seven houses move. Then the first block of C, on its own, by the highway: its 16 fronts can all be built from models we have now (Codex found this). Its frame time is measured on a wet night and its picture shown before a second is started. After that B, C, D, E and F can run at once, since none touches another's files.

Everything else on the street exists: the theatre, the ten-floor bank, Beepis's offices, the courthouse, the point building, the office block, the houses and apartments, the signal tower, the bandshell, the shelter and the boat ramp.

**What it costs to draw.** The fronts within 200 m of the busiest spot are 827 surfaces and 190,000 triangles. Gully's on a wet night draws about 1,500 calls, against a limit of 4,150. The backs of the blocks, people, cars and shadows come on top, which is why the first block is measured alone.

## Built so far

**The first block of Main**, Eleventh to Twelfth, both sides, on the branch `oxgate/main-block-1` (Windows 658 and 659). Not on main.

![The first block from above](../../art/map/oxgate_main_1_above.png)
![The first block by day](../../art/map/oxgate_main_1_day.png)
![The first block on a wet night](../../art/map/oxgate_main_1_wet_night.png)

![The end wall on Twelfth Street, north side](../../art/map/oxgate_main_1_end_ne.png)
![The end wall on Twelfth Street, south side](../../art/map/oxgate_main_1_end_se.png)
![The end wall on Eleventh Street, south side](../../art/map/oxgate_main_1_end_sw.png)
![The end wall on Eleventh Street, north side](../../art/map/oxgate_main_1_end_nw.png)

Sixteen shops you can walk into, two alleys, parking at the kerb and behind, crosswalks.

**The two sides are not alike.** The first build had them as mirror images. Now eight of the shops are 5 or 10 m less deep than the rest, with a yard behind: a garage, a shed, a tree, staff cars. The homes behind are an apartment building on the south, and five houses at uneven distances on the north, with gardens. Their cars stand straight off the alley on the north and in a lot of their own on the south. No street tree or parked car faces another across Main, and the two bus stops are at opposite ends. The rest of Main's trees are still drawn as even fours: each block gets the same treatment when it is built.

**The end walls** have windows upstairs, and three of the four have the shop's name painted on the brick. **At night** the rooms behind the open doors are lit.

Different from the drawing: each alley is 3.8 m nearer the shops, because the city stands a street lamp where its mouth was.

**Main from Twelfth Street down to Sixth**, blocks 2 to 7, on the branch `oxgate/town` (Windows 665). Each block's trees, yards, cars and homes are a file of its own, `tools/oxgate_blocks/b<n>.py`; `tools/make_oxgate_main.py` builds whatever files are there.

![Block 2 from above, looking west](../../art/map/oxgate_main_2_above.png)
![The Eleventh Street lot behind the apartment building](../../art/map/oxgate_main_2_lot.png)
![On foot in block 3](../../art/map/oxgate_main_3_foot.png)
![Blocks 4 and 5 from above](../../art/map/oxgate_main_4_above.png)
![Block 6 from above, the students' shops on the right](../../art/map/oxgate_main_6_above.png)
![On foot in block 6](../../art/map/oxgate_main_6_foot.png)

Stand-ins: the fourplexes are the big Victorian and brick houses, and the shops use the fronts the kit has.

**Main from Sixth Street down to Water Street**, blocks 8 to 15 (Windows 666). Main now stands from the highway to where the river's edge will be.

![Block 8: the railroad's signal tower on the right](../../art/map/oxgate_main_8_above.png)
![The railroad crosses Main](../../art/map/oxgate_main_9_foot.png)
![Block 10: Beepis' head office, the church, the courthouse behind](../../art/map/oxgate_main_10_above.png)
![Block 11: the courthouse green and the Fifth Street Building](../../art/map/oxgate_main_11_above.png)
![Block 12: the bank tower](../../art/map/oxgate_main_12_above.png)
![Block 13: the movie palace](../../art/map/oxgate_main_13_above.png)
![Block 14: the lots on both sides](../../art/map/oxgate_main_14_above.png)
![Block 15: down to Water Street](../../art/map/oxgate_main_15_above.png)

There are no streets beside the railroad: Cherry and Court stop at Mill Street, as the drawing has them. Traffic lights stand at the highway, College Avenue, Mill, Fourth, Second and Water Street. Six cars at most are parked on a square, so the lots look emptier than the drawing.

Different from the drawing: behind the four big buildings the alley is 7.6 m further from Main, past the street lamps, because their backs reach into the old one. The point building stands clear of Market Road, which is the road that was there already.

Not in it yet: the crossing's gates and bell, the train, the courthouse's own bays, and what the big buildings hold inside. Also missing: each shop's own trim and door colours, hours, anyone serving, and the bus.

**The gorge at Main, a first piece**, on the branch `oxgate/river` (Windows 670). 360 m of it, from z 7770 to 8130, closed at both ends until the rest is cut, with Main Street's bridge over it: 371 m of deck, 28.6 m over the water, on the game's own piers. `tools/make_oxgate_river.py` cuts it and `tools/oxgate_gorge.gd` walks it.

![The first piece of the gorge from above](../../art/map/oxgate_river_1_above.png)
![The bridge from the park's ground](../../art/map/oxgate_river_1_park.png)

**The gorge at Main, its whole length** (Windows 671): 800 m of it, from z 7550 to 8350, the park's 760 m flat at 1.0 m along its east shore, still closed at both ends until the ring is cut. Three lines of the map's corners went down, so it shows from far off, and three uneven spurs stand out of the west bank. The bridge is level: its road is stored at 29.20 m, and it wears Main's own look, a kerb and a 3.7 m walk each side at 29.43 m, with the rail outside the walks. The stair and the lift are built to that: both rise 28.43 m from the park. Not there yet: the two roads down, the stair, the lift, the ramp and the dock, the bridge's own model (its piers are the game's plain ones), anything growing or built in the park.

![The gorge from above](../../art/map/oxgate_river_2_above.png)
![Along the bridge's south walk](../../art/map/oxgate_river_2_walk.png)
![The bridge from the park](../../art/map/oxgate_river_2_park.png)
![The bridge and the town from the west bank's point, evening](../../art/map/oxgate_river_2_west_point.png)

**The bluff stair** (Windows 672): 173 steps in eight flights beside the bridge, from a landing by Water Street at the walk's height down to the park, a block scene on the bank's square (`mods/base/blocks/oxgate_gorge_stair.tscn`). Its landing is the bridge model's stone one (Windows 674).

![The stair from the park](../../art/map/oxgate_river_3_stair_foot.png)
![The stair and the bridge's east end from above](../../art/map/oxgate_river_3_stair_above.png)
![From the stair's head](../../art/map/oxgate_river_3_stair_head.png)

**The park's road** (Windows 673, the way down; Windows 676, the loop): one road, 762 m, one lane and one way. It leaves Water Street 348 m north of Main at 45 degrees, all but level as far as the brow, straightens over two bends and runs down the bank at 9 in 100 on a bench 18 m wide cut into the slope, with a wall on its uphill side where the cut is deep. On the park it is level along the bank's foot and passes under the bridge between the pier and the stair's foot, 2.9 m from the one and 3.2 m from the other, which is why it is one lane. South of the bridge it climbs the bank the same way and comes back to Water Street 378 m south of Main. A car goes down one leg and up the other and meets nobody. Written by `tools/make_oxgate_river.py` (`ROAD_TOP`, `ROAD_BENDS`, `ROAD_FOOT`, `ROAD_PARK`, `ROAD_UP_FOOT`, `ROAD_UP_BENDS`, `ROAD_OUT`).

![The north road from above](../../art/map/oxgate_river_4_road_above.png)
![On the road, halfway down](../../art/map/oxgate_river_4_road_down.png)
![Its mouth on Water Street](../../art/map/oxgate_river_4_road_mouth.png)

**The bridge's model** (Windows 674): `oxgate_gorge_bridge`, painted, stands in a block of its own on the square under the bridge's east half (`mods/base/blocks/oxgate_gorge_bridge.tscn`, written by the tool). It is the girders, eleven piers, abutments, stone parapets with a steel rail, lamps, the overlook and the stone landing at the stair's head. Over the gorge the road wears the look `main_street_bridge`, Main's without the road's own rail and piers, so the model's railing is what keeps a car on the deck. From the bridge's south walk a walker now steps over the landing to the stair without going round.

![From the sidewalk, looking down to the river](../../art/map/oxgate_river_5_bridge_sidewalk.png)
![The bridge from above](../../art/map/oxgate_river_5_bridge_above.png)
![From the park](../../art/map/oxgate_river_5_bridge_park.png)

**The lift's opening and the west end** (Windows 675): the bridge's south railing has a 2.5 m opening kept for the lift, over a 28 m drop. Until the lift stands there a plain steel gate shuts it. The bridge's model is built with one square, 194 m from the bridge's west end, so on the shortest view (160 m) a player coming from the west is on the deck 34 m before its railings are drawn. A block at that end holds the two railings as solid shapes, with nothing drawn, so nobody goes over the edge there. The model and the stair are now each the block's own piece, which is what gives them their far copies: the bridge's from 420 m, the stair's from 160.

![The stair and the bridge from the park's shore](../../art/map/oxgate_river_6_stair_from_the_shore.png)

Different from the drawing: the park meets the water as a stone slope, not a quay wall with ladders. The game has no ladder, and a swimmer pulls out over 1.1 m at most; on the slope anyone wades out anywhere. The park is 1.0 m over the water, where the drawing had 1.2. Stand-ins: the bridge is the country road's plain deck and piers.

## What this changes from the drawings he signed

- **Shop widths** are the models' own (7.5, 12 and 15 m), so rows can be built. The number of floors changes with them on some fronts.
- **The flats behind the strip, north side**, are five houses of four flats. The signed drawing has one building, as on the south.
- **Trees on Main.** The signed drawing has none. These stand in pits at the kerb and leave 2.2 m of pavement.
- **The point building** at Market Road takes the end of one alley.
- **The shops west of the green** had three doors facing it at Main's end. One corner shop stands there now, with its door on the corner.
- **One lot of the big old houses' third block** is a fourplex and one a duplex. The signed drawing has a big house on each.
- **The north side facing the courthouse** has one office block where the signed drawing has small shops. Bramwell Feed & Seed and Flags & Trophies went to make room; the farm co-op's store off Market Road already sells feed.
- **The back streets' shops** are counted and sized as the models allow: 47 where the drawing had about 45, three to a side facing the green.
- **Seven houses built this month at the west edge** move over the river. The signed plan runs Main through where they stand.
- **Three parking lots are new.** The one at College Avenue is a single row behind the six student houses he signed, which stay; the other two are on land no drawing covered.
- **Two signed lots by the railroad are 8 m shorter.** The railroad has moved since that drawing, and one lot ran onto it.
- **Three blocks of homes** south of Main, between the big old houses and the highway, were on no drawing. So was the yard by the railroad with the signal tower.
- **The riverside park is low**, by the water. The signed one was level with Water Street.

## Not checked

- **Only the first block of Main is built**, on a branch (below). Everything else has not been driven or seen in the game: its numbers are from the drawing and the models.
- Cutting the park needs finer ground than the map's 100 m squares. The game's earthworks do that, and it has now been tried here, 28 m deep (Windows 670): a player walks in, swims, gets out and climbs back to Water Street.
- With only this piece dug, the river is a still pool, closed at both ends, until the rest of it is dug.
- Whether the shutters and shopkeepers of today's shops work on these buildings without changes.
- The lift. The game has one that carries people, at the South Ditch station, on a timetable. This one is 26 m, taller than that, and has not been tried.
- The duplex was made for a newer town. Whether it looks right among old houses has to be seen.
- What the parked cars in the lots cost to draw. Nor whether 1,010 spaces is the right number for this many shops: it was set by the walk, not by counting customers.
- Cars stopping for a train is new to the game's traffic. So is a train on open ground that players can walk onto: the metro runs on its own track.
- The clearances for hydrants, bus stops and crossings are this plan's, not read from a code.
- The names are proposals.
