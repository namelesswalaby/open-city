# Oxgate, the whole town

**A drawing, finished and not yet checked by anyone else. Nothing here is dug or built.** It follows [walaby's brief of 2026-12-22](oxgate_brief.md), and where it differs from [the older layout](oxgate_master_plan.md), this one wins. It covers the water and where everything goes, the districts nobody had drawn, the homes at the edges, the newer bridge, the theme park, the students' path with the strip round it, and the order to build it in. Downtown, the works, the university and the strip's own lots stay as [the signed drawings](oxgate_master_plan.md) and [the slice](oxgate_slice.md) have them.

![The water and the layout](../../art/map/oxgate_town.png)

`python tools/plan_oxgate_town.py --draw` draws it and checks it (`PLAN_TOWN: PASS`), against today's `region.json`.

## The water

- **The ring river** leaves today's river at (-1500, 7440), goes round the north and comes down the west side at x -8300, past the riverside park and Main's bridge as they were already drawn. It is 13.5 km long and about 150 m wide, and it wanders.
- **It misses the highway's junction.** The sketch had the bend over the place where `row_3_1` meets the highway. It now passes under the highway 450 m north of there, so the junction stays dry and level, 321 m from the water.
- **The open water** runs along the south and up the south-east into today's river. The shore is uneven on purpose.
- **The town stays up where it is**, on its gorge. None of the 295 squares already in the game is wet or lowered. The nearest of the 1,515 signed buildings and lots is 116 m from water.
- **The river that ran through the middle of the older layout is gone.** The ring and the open water do its job, so the town is in one piece.

## The bridges

| Road | Where | What it crosses |
|---|---|---|
| `row_3_1`, west | (-7100, 4750) | the ring |
| `row_3_1`, east | (-4100, 4750) | the ring |
| **`row_3_1`, the newer bridge** | (-1086, 4750) | today's river. It stands 4.8 m over the water now, too low for a boat; the new one rises in the middle |
| The highway | (-6450, 4300) | the ring |
| `col_-5_1` (Water Street's road) | (-8050, 5200) | the ring |
| `col_-2_2` | (-3250, 5200) | the ring |
| `row_4_1`, twice | (-8300, 6350), (-1895, 6350) | the ring |
| Main Street | (-8300, 7950) | the ring |
| Bottom Road (`row_6_1`) | (-8300, 9550) | the ring |
| The passenger railway, on its own | (-4381, 4484) | the ring, 387 m from the nearest road bridge |
| The freight railway, on its own | (-8301, 7487) | the ring, 463 m from the nearest road bridge |

With any one of the nine new road bridges shut, every part of town still reaches the hospital, 2.6 km further at worst.

## The railways

- **Passenger**: downtown to Port Accord, 10.8 km, on the land all the way. **Proposed: it ends at Union Station**, a block north of Main, since it has no land to run south on. Its track carries on across Main as the glass works' siding, for freight, and stops short of Viaduct Street. So Viaduct Street needs no viaduct, and there is always a way past a stopped train.
- **Freight**: the second railway, east and west, where it was agreed. No passenger train goes to the college.

## What moved from the agreed layout

- **The fairgrounds** come about 390 m north, on to dry land at the shore. Their old place is under the open water.
- **The parks and schools of the east and south sides** stood in matching pairs either side of Main. They do not now.
- **The truck stop and the yards** no longer face each other across the highway like a mirror.
- **The farm at (-2800, 9550)** would be in the open water. It goes.

## The districts nobody had drawn

`python tools/plan_oxgate_districts.py --draw` draws them and checks them (`PLAN_DISTRICTS: PASS`): 81 new streets, 58 km of them, 4,749 homes and 50 other places. A home here is a place to live, not a building; there are 2,652 lots.

- **It thins out.** 10 homes to a built-up hectare near downtown, then 8, 3 and 2. The usual lot goes from 840 m2 to 2,000 m2, half an acre.
- **Not only houses.** 61% of the homes share a building: 494 duplexes, 176 fourplexes, 79 rows of five and 69 blocks of twelve flats.
- **Everyone can park.** Every home has at least one space, every place has room for the cars it draws, and every car park has a way in.
- **Behind the streets**: allotments, garages, greens, overgrown lots, woods, hay and pasture.
- **The freight railway** has a crossing at least every 1.6 km.
- **What an ordinary shop sells is not settled here.** The owners and tenants below are proposals.

### The north side, the old village and the second corner

![](../../art/map/oxgate_district_north.png)

The oldest streets, up against the cereal works: small houses, duplexes and fourplexes, many of them rented from Beepis. The streets stop and start, and the blocks are one, two and three squares long. The old village stays as it is in the game, and the second corner is where Station Street meets Corner Street. North of Finch Street the lots get bigger, and Back Lane bends along the edge of the country.

| Place | Who owns it, who rents | How you get in, what is behind | Spaces it needs |
|---|---|---|---|
| The second corner | Two old families own the four buildings; a grocer, a barber, a cobbler and a bar rent them, with flats over | doors on the corner, a yard with the bins and the vans behind each | 55 |
| Mill Street church hall | The parish; the co-op rents the hall on weekdays | door on Mill Street, a yard at the side | 40 |
| Warp Street corner bar | The brewery owns it, a widow rents it and lives over it | beer comes in from the side street | 14 |
| Beepis housing office | Beepis owns it and half the houses round it | rent is paid at the front, the repair vans park behind | 18 |
| Mill School | The city | the bus loop on Plover Street, the yard behind | 45 |
| Mill Park | The city | a ballfield, a shelter and swings | 22 |
| North School | The city | a door on Mill Street, the yard behind | 32 |
| Old village market | The grocer who is there now, and the sale yard's trustees | stock comes in from the farm road | 28 |

### The rail yards and the station

![](../../art/map/oxgate_district_strip.png)

The yards lie between the two railways, with three sidings off the freight line. Union Station is as it was signed; what is new is its car park on the north, at the end of Station Street.

| Place | Who owns it, who rents | How you get in, what is behind | Spaces it needs |
|---|---|---|---|
| Rail yards | The freight railway | trucks in from Dock Road at the east end, crews by the footbridge from Station Street | 45 |
| Station car park | The passenger railway | a covered walk to the platform; the taxis and the bus turn here | 90 |

### The highway: the truck stop, the elevator and the shops

![](../../art/map/oxgate_district_highway.png)

Coming over the ring you meet the truck stop first, on its own, then the yards on the other side, a wood, the elevator, and then the shops thicken towards the hospital. South of Viaduct Street they thin out again to a bar and a bait stall.

| Place | Who owns it, who rents | How you get in, what is behind | Spaces it needs |
|---|---|---|---|
| Grain elevator | Beepis | trucks: booth, scale, unload under cover and out by their own gate; staff walk in from the east | 28 |
| Truck stop | A family from out of state; the diner is rented to the cook | trucks round the back, cars at the front, never the same gate | 60 |
| Self-storage | A dentist in Damhead | one gate with a keypad | 10 |
| Lumber yard | The third generation of one family | trucks load in the yard behind the shop | 40 |
| Motel | A couple who live behind the desk | twelve rooms in an L, doors on the car park | 24 |
| Used cars | A man with his face on the sign | the bad ones are kept behind the hut | 40 |
| Tyres and exhausts | The used car man's brother; they do not talk | a heap of tyres behind | 14 |
| Farm machinery dealer | A firm from Port Accord | tractors on the grass, parts at the back | 24 |
| Drive-through chicken | A chain; the manager rents from the motel couple | one lane round the building | 26 |
| Bowling alley | Beepis's old sports club bought it | lanes at the back, a bar at the front | 70 |
| Pawn and loans | The landlord of half of Dock Street | one door, one camera | 14 |
| Fruit stand | Whoever is out of work that summer | a lay-by and a table | 8 |
| Boat and caravan sales | A family from the river flats | boats on trailers, two caravans lived in behind | 30 |
| Roadside bar | A retired truck driver | a gravel lot and a porch | 36 |
| Farm stall and bait shop | The people of Heron Lane take turns | ice, worms and eggs | 14 |

### The east side

![](../../art/map/oxgate_district_east.png)

The newer half. Close streets by the hospital and the mall, a second small centre where Main meets the mile road, then lanes, fields and woods. By the last mile road it is farmhouses and half-acre lots. The city park has its pond, and the cemetery its one loop.

| Place | Who owns it, who rents | How you get in, what is behind | Spaces it needs |
|---|---|---|---|
| Main at the mile road: filling station and garage | The man who runs it | the tow truck lives behind | 14 |
| Main at the mile road: grocery | A company in Port Accord owns the land; the grocery rents it | trucks unload on the back lane | 38 |
| Bank of the east side | The bank owns it, uses the ground floor, and rents the floor over to a dentist and two lawyers | staff park behind | 30 |
| Post Street shops | One landlord, four shops: laundry, takeaway, shoe repair, a video shop hanging on; six flats over | bins and vans on the back lane | 28 |
| Tern Street church | The parish | the hall behind | 40 |
| Garden centre and feed store | A farm family from Dairy Lane | a yard of gravel and pots behind | 40 |
| East School | The city | buses on School Street | 45 |
| East ballfield | The city | a backstop, two benches, a stand | 32 |
| Pond School | The city | buses on Pond Lane | 40 |
| City park | The city | the pond, the hill for sledges, a boathouse with ices in summer | 60 |
| Elevator Park | The city; Beepis paid for the swings and says so on them | swings and a slide | 20 |
| Orchard Park | The city | the old orchard, left as trees | 16 |
| Cemetery | The city | a chapel, a tool shed, one loop of road | 28 |
| South ballfield and South-east School | The city | one car park between them | 60 |
| East fire house | The city | engines out on to the mile road | 14 |
| Mile road car dealer | The mayor's cousin | new ones at the front, repairs behind | 60 |
| Main Street laundromat and bar | Two brothers | the vent and the bins behind | 34 |
| Station Street East clinic | The hospital; Beepis's name on the door | ambulances at the side | 30 |

### The south side and the fairgrounds

![](../../art/map/oxgate_district_south.png)

Porch houses below Viaduct Street, thinning to Heron Lane by the water. The fairgrounds stand on the shore: a dirt track, a grandstand, four barns and a field for parking. People come in from Bottom Road, where the students' path ends; animals and trucks use the east gate.

| Place | Who owns it, who rents | How you get in, what is behind | Spaces it needs |
|---|---|---|---|
| Viaduct Street shops | The bakery owns its half; a landlord the rest: a pawnshop and a tax man | ovens and vans on the yard behind | 38 |
| South School and Viaduct Park | The city | buses on Saddler Street | 45 |
| Bottom Road stores | The family who live over it | a loading door at the side | 18 |
| South side church | The parish | a graveyard no one new goes into | 24 |
| Fairgrounds | The county; the dirt track is let to a racing club | one gate for people on Bottom Road, one for trucks and animals at the east end | 1200 |

### The second college

![](../../art/map/oxgate_district_college.png)

Main Street runs on 450 m to its front door. Workshops and deliveries are on the back road, two halls of residence stand by the gate, and the students who rent live on Lab Street.

| Place | Who owns it, who rents | How you get in, what is behind | Spaces it needs |
|---|---|---|---|
| The second college | The state | buses and visitors at the front on Main, deliveries by Workshop Road | 300 |
| College shops | The college owns it; a copy shop, a pizza place and a bookshop rent it | bins behind, on the lot | 24 |

## The home plots

![](../../art/map/oxgate_plots.png)

`python tools/plan_oxgate_edges.py --draw` draws and checks this and everything below (`PLAN_EDGES: PASS`).

147 homes on 16 lanes that bend, north and north-west, inside and outside the ring. The smallest plot is 2,905 m2, about 0.7 of an acre; the usual one is twice that. Trees stand round every plot. From the lane, 73% of the houses are hidden along three quarters of their stretch or more; the others can be seen, on purpose.

### One lane in full: Sawmill Lane

![](../../art/map/oxgate_lane.png)

Six homes, 45 rooms. You can walk into every room from the front door, and every room people sit or sleep in has a window.

| | Who lives there | Outside | Cars | Model |
|---|---|---|---|---|
| 1. The old farmhouse | A widow and her grown son; she sells eggs | a barn, a hen run | 2 | the farmhouse we have, remade with rooms |
| 2. The long low house | A crane driver, a nurse and three children | a pool, a trampoline | 3 | new |
| 3. The cabin | A retired river pilot | a woodpile, a rowing boat | 1 | new |
| 4. The mobile home and the big shed | Two brothers who fix engines | a shed bigger than the house, five cars | 4 and the wrecks | the mobile home we have, remade with rooms |
| 5. The brick house | A teacher and her mother | roses, a greenhouse, beehives | 2 | new |
| 6. The barn someone moved into | A sculptor and whoever is staying | steel birds, a kiln, a goat | 3 | new |

They own their homes, but the brothers rent their ground from the widow.

## The river homes

![](../../art/map/oxgate_river_homes.png)

147 homes on six lanes, over the river and still Oxgate. 25 are at the water with a jetty each. The rest use the landing: a slip, a bar, a store and a car park. The lowest house stands 2.6 m over the river. The gardens in front of them run down to it.

## The newer bridge

![](../../art/map/oxgate_newer_bridge.png)

- **Higher**: the road is 11 m over the water, so a towboat has 9 m under it. Today's is 4.8 m.
- **Gentle**: 1 in 25, 615 m from land to land, clear of the junctions either side.
- **For the shift**: two lanes, shoulders, and a 3 m path behind a barrier for people who walk or cycle to work.
- **Why it matters**: from Main and the highway to Walaby's is 11.0 km with it and 19.5 km without. From the second college it is 7.8 km, against 22.7.

## The theme park nobody built

![](../../art/map/oxgate_theme_park.png)

Twelve piles of what the lorries left, 161 loose pieces: steel tube, timber, concrete rings, cable drums, lengths of track, crates, wrapped seats, tyres, planks. A hut, two containers, one slab, a fence with gaps, and a dirt track from the end of `col_-2_2`. No rides. (Proposed: the company that bought the land ran out of money, and nobody has come for the materials.) **Where it goes is walaby's.** It can move whole, since nothing else depends on it.

## The students' path, and the strip round it

![](../../art/map/oxgate_path.png)

12.6 km: the college to Gully's along both sides of Main, down past the mall to the fairgrounds' gate, and back up the east side. A short stretch across the college's front joins the ends, so with any one stretch shut you can still walk between all three.

- **Kept from the cars**: at least 5 m between the path and any road, driveway or parked car, but where it crosses one. Three signed car parks, two by the hospital and one behind Main's south side, keep their edges and leave 2.5 m of grass along the path. No bay in the game today is on it.
- **Lit**: a lamp every 27 m, 464 of them.
- **Crossings**: it meets a road 27 times, and every one is protected. Ten have their own lights, on Main, the mile roads, Bottom Road and the mall's drive. Seventeen are raised, on the smaller streets.
- **Behind Gully's and by the mall**, Thirteenth Street stops being a street. It becomes a 6 m lane for the strip's deliveries and staff, with the path beside it. The lots keep their edges.
- **By the hospital and by the mall**, University Avenue and Court Street keep their two lanes, and lose the parking and one pavement to the path. Ambulances come in from Station Street, which does not change.
- **On the strip**, the businesses near the lights that have no driveway on the highway are reached by that lane.

## The build order

Proposed. Nothing starts until walaby says so, but for the one block of Main he has agreed to, on its own branch.

| | What is built | Size | What you can do when it lands |
|---|---|---|---|
| **1** | One block of Main, west of the highway | 16 fronts, seven houses moved | walk it on a wet night. Its frame time decides how the rest is built |
| **2** | The newer bridge | one road, 615 m, no digging | jump it, and take a boat under it |
| **3** | The theme park, once its place is settled | 12 piles, a track, a fence | throw things about |
| **4** | The strip redrawn round the path, and the path from the hospital to the mall | 0.9 km of the strip | walk from the mall to Gully's without crossing traffic, but at Main |
| **5** | The rest of [the slice](oxgate_slice.md): Main to the river, and the park | the slice's own list, 59 commits with 1 in it | the whole of Main |
| **6** | Sawmill Lane | 6 homes, 45 rooms | visit, or break in |
| **7** | The water, from the open water upward: the south shore, the west side, the north, then the east. Each cut is dug before the bridge over it (walaby's order, 2026-12-23: ground and water, then city pieces, then roads) | 1,127 squares, 9 road bridges and two for the railways | go by boat, further each time |
| **8** | The highway's shops, the truck stop and the elevator | 15 places | drive in from the north through a town |
| **9** | The north side and the old village | 141 squares, 1,351 homes | |
| **10** | The south side and the fairgrounds, after the south shore | 88 squares, 733 homes | race on the dirt track |
| **11** | The east side, from the hospital outward, each part with its stretch of the path | 457 squares, 2,622 homes | |
| **12** | The second college, and the last of the path | 11 squares, 43 homes | |
| **13** | The railways and the station | 10.8 km of passenger line | ride to Port Accord |
| **14** | The river homes, then the other home plots, a lane at a time | 157 and 272 squares, 288 homes | |

9 and 11 are far too big for one go. Each is built a few streets at a time, and each piece is looked at in the game before the next.

## The cost

- **Time and tokens: not known.** Nothing this size has been built and metered here. The first block is timed and metered, and this table gets its numbers from that.
- **Homes**: 5,043 with the plots and the river. About 700 squares of streets and homes, and 1,127 of water. Oxgate has 295 squares in the game today.
- **Models to make for homes**: the fourplex, the row of five, and the six houses with rooms. The other kinds have a model already.
- **Models to make for the rest**: the bridge, a jetty, the park's twelve kinds of piece, and a few of the shops. The others were matched by name to models we have; nobody has looked at each one in its place.
- **Frame time**: not known for any of it. The game draws what is near, so what counts is the busiest spot. That is Main, which is why it is measured first.
- **Loose pieces**: 161 at the park, all asleep until touched. What they cost when a player sets them all off, and what guests see of it, has to be measured before the piles are made.

## Open: for walaby, nobody else

| | What is drawn meanwhile |
|---|---|
| Which street is the boulevard | nothing is marked as one |
| Five lanes on the highway | the road is shown, not its lanes |
| Where the theme park goes | the roadless gap west of the river, 605 m from the railway |
| Where the first railway ends | Union Station, as above |

## Not checked

- Nothing has been driven, walked or seen in the game. How many of these homes the game can draw at once has not been measured.
- The path's crossings are placed on the drawing. How long people and cars wait at them has not been worked out.
- Whether a delivery lorry can turn into the 6 m lane behind Gully's.
- The strip's road on its branch was built before this and has no path. It has to be changed to match.
- The bridge's legs, and how the game's boats steer between them.
- Only Sawmill Lane has its rooms drawn. The other home plots and the river homes are plots, houses and drives.
- The railway meets the east-west motorway at (-1345, 252). The check counts it as a level crossing; it has to go over or under, as item 777 drew it.
- How boats cross from the ring to today's river, which is much narrower.
