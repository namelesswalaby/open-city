# Oxgate's slice, in full

walaby, 2026-12-21: "I said lets prepare oxgate as a vertical slice literally twelve hours ago, and somehow we still dont have a development plan." This is the plan for the slice: from Gully's down the highway to the corner, down Main Street to the river, over it, and down to the park. About 2 km. **Nothing on it is dug or built until he says so.** [The layout](oxgate_master_plan.md) shows where it sits in the whole town.

`python tools/plan_oxgate_slice.py --draw` draws it and checks it (`PLAN_SLICE: PASS`).

## 1. The highway strip

![The strip](../../art/map/oxgate_slice_strip.png)

Five lanes with a flush turning lane, lights hung over the road, Oxgate Motors and Gully's lit after dark. The buildings and lots are in the game now. The corner's own drawing, with cars and a bus turning, is [here](../../art/map/oxgate_corner_b.png).

## 2. Main Street

**150 fronts.** Every one has a door you walk in by. 145 are open for business, 5 are to let, and 45 have something to do inside. [The full list](oxgate_slice_fronts.md) has each one's number, name, trade, hours and building.

![Sheet 1](../../art/map/oxgate_slice_main_1.png)
![Sheet 2](../../art/map/oxgate_slice_main_2.png)
![Sheet 3](../../art/map/oxgate_slice_main_3.png)
![Sheet 4](../../art/map/oxgate_slice_main_4.png)

**The street**: 14 m between kerbs, a lane each way, parking both sides, no raised middle. Lights at the highway, College Avenue, Mill, Fourth, Second and Water Street. 45 lamps, 116 trees in pits at the kerb, 16 hydrants, 8 bus stops. 218 parking bays, with at most 72 cars stood in them: about 900 parked cars once brought the crossroads to 11 frames a second.

**If Main is blocked** by the river, go south on Water Street, east on Court Street and north on First Street, back to Main: about 300 m (Codex's route). Those stretches are built with the first two blocks from the river.

**Parking lots.** walaby, 2026-12-22: "really bud no parking lots".

![The parking lots from above](../../art/map/oxgate_slice_lots.png)

Eight lots, 665 spaces, each on the back street behind the shops with its way in from the side street. None is on Main and none faces the green, as he signed downtown. No shop door is more than 202 m on foot from one.

| Lot | Spaces | Accessible | Who parks there | |
|---|---|---|---|---|
| Second Street | 92 | 4 | public, paid; the theatre's crowd at night | signed |
| Market | 92 | 4 | public, paid; wedding guests at Mendez Hall | signed |
| Fifth Street Building | 92 | 4 | its tenants by day, anyone after six | signed |
| Mill Street | 84 | 4 | public; shift change | signed, 8 m shorter |
| Grocery | 29 | 2 | the grocery's customers | signed, 8 m shorter |
| College Avenue | 92 | 4 | public, paid; tows at midnight | new |
| Permit | 92 | 4 | students with a permit, and their visitors | new |
| Strip | 92 | 4 | free; the shops at the highway end | new |

- **Apartments** have a row of 25 spaces each off the alley, 100 in all. The big old houses have their carriage houses.
- **By the highway**, the strip's own lots are in the game now.
- **Cars**: at most 119 stand in the eight lots, so they look used without filling up. More would slow the game.
- Lamps and pay stations are already made. Accessible spaces follow the [2010 ADA Standards](https://archive.ada.gov/regs2010/2010ADAStandards/2010ADAStandards.pdf), table 208.2.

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

The town stays up at 29 m and the river is 28 m below it. The park is cut out of the gorge's side: 80 m of flat ground by the water, 760 m long. Two roads run down to it, one each way from Main, so you can drive down one and up the other. A stair of 158 steps comes straight down beside the bridge. A lift goes from the bridge's pavement to the same place, for anyone who can't take the stair. There is a boat ramp, a river walk that steps round one of the bridge's piers, a bandshell and a picnic shelter.

## What has to be made

| | Made of | Who | Commits |
|---|---|---|---|
| **A. The strip** | the road from Elm to Court with the look of item 787; the corner and its lights; Motors' and Gully's fronts and driveways (788); traffic's turns (782, 783) | PC the first two, Macs the others | 4 |
| **B. Models** | three wide shop fronts, two narrow, the two corners the other way round, and the fourplex | PC | 8 |
| **C. Main Street** | 15 blocks, both sides at once, from the highway to the river, each with the parking behind it | PC | 15 |
| **D. Inside** | hours for the new trades, meals anywhere, clothes and hair in a shop, a drink, the bank, the four new things, and the office lobbies' boards and elevators | Macs | 10 |
| **E. The river** | the gorge, the bridge, the park and its bank, the two roads, the stair and the ramp, the lift, the planting and buildings, boats | PC, Macs the boats and the lift | 8 |
| **F. The whole route** | driven and walked on a wet night, filmed, and put right | everyone | 1 |

**46 commits.** A comes first. Then the first block of C, on its own, by the highway: its 16 fronts can all be built from models we have now (Codex found this). Its frame time is measured on a wet night and its picture shown before a second is started. After that B, C, D and E can run at once, since none touches another's files.

Everything else on the street exists: the theatre, the ten-floor bank, Beepis's offices, the courthouse, the point building, the office block, the houses and apartments, the signal tower, the bandshell, the shelter and the boat ramp.

**What it costs to draw.** The fronts within 200 m of the busiest spot are 827 surfaces and 190,000 triangles. Gully's on a wet night draws about 1,500 calls, against a limit of 4,150. The backs of the blocks, people, cars and shadows come on top, which is why the first block is measured alone.

## What this changes from the drawings he signed

- **Shop widths** are the models' own (7.5, 12 and 15 m), so rows can be built. The number of floors changes with them on some fronts.
- **Trees on Main.** The signed drawing has none. These stand in pits at the kerb and leave 2.2 m of pavement.
- **The point building** at Market Road takes the end of one alley.
- **The shops west of the green** had three doors facing it at Main's end. One corner shop stands there now, with its door on the corner.
- **One lot of the big old houses' third block** is a fourplex and one a duplex. The signed drawing has a big house on each.
- **The north side facing the courthouse** has one office block where the signed drawing has small shops. Bramwell Feed & Seed and Flags & Trophies went to make room; the farm co-op's store off Market Road already sells feed.
- **Three parking lots are new.** The one at College Avenue takes the place of six houses let to students; the other two are on land no drawing covered.
- **Two signed lots by the railroad are 8 m shorter.** The railroad has moved since that drawing, and one lot ran onto it.
- **Three blocks of homes** south of Main, between the big old houses and the highway, were on no drawing. So was the yard by the railroad with the signal tower.
- **The riverside park is low**, by the water. The signed one was level with Water Street.

## Not checked

- **Nothing has been built, driven or seen in the game.** Every number is from the drawing and the models.
- Cutting the park needs finer ground than the map's 100 m squares. The game's earthworks do that elsewhere; it has not been tried here, 28 m deep.
- With only this piece dug, the river is a still pool, closed at both ends, until the rest of it is dug.
- Whether the shutters and shopkeepers of today's shops work on these buildings without changes.
- No lift in the game carries people yet. Until this one works, the only way down without steps is the road, which is steep for a wheelchair.
- The duplex was made for a newer town. Whether it looks right among old houses has to be seen.
- What the parked cars in the lots cost to draw. Nor whether 665 spaces is the right number for this many shops: it was set by the walk, not by counting customers.
- The backs of the blocks follow the signed drawings and have no names yet.
- The clearances for hydrants, bus stops and crossings are this plan's, not read from a code.
- The names are proposals.
