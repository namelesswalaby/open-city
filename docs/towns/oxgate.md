# Oxgate: the town's plan

**The whole town on one sheet, with the gorge and the build order: [the layout and build order](oxgate_master_plan.md) (2026-12-22; not yet a complete development plan). The slice, drawn in full: [Oxgate's slice](oxgate_slice.md).** This page is the detail behind it.

**Status: draft 6's placement agreed** (walaby, 2026-12-14, asked whether it reads as the town he wants: "Yes, that's it"). **The detail drawings, district by district, have begun: downtown, the first, is signed off (walaby, 2026-12-14: "Looks right"). The cereal works, the second, are signed off too (walaby, 2026-12-14: "Looks right"). The glass works, the viaduct and the river flats, the third, are signed off as well (walaby, 2026-12-14: "Looks right"). The Victorian quarter and the arena, the fourth, are signed off (walaby, 2026-12-14: "Looks right"). The university, the fifth, is signed off (walaby, 2026-12-14: "Looks right"). The crossroads, the sixth, is signed off (walaby, 2026-12-14: "looks good"). **What the six drawings still leave out is listed under "What the detail drawings do not show yet"**, after walaby asked about sidewalks. Nothing in the map is changed yet.** Written by Claude on the PC from what walaby decided on 2026-12-14. Nothing here is built until he signs this page off, and the map changes only after that, one section at a time.

## Why Oxgate comes before Damhead

walaby, 2026-12-14: "maybe we should start with oxhead ... I am able to reflect on things better there then we can take those design lessons and move forward." Damhead's plan (`docs/towns/damhead.md`) is kept as it stands and picked up again after Oxgate.

## What it is modelled on

Two Midwest cities: **Terre Haute, Indiana**, and **Battle Creek, Michigan** ("its kinda similar to terre huate in many ways"). The research is ChatGPT's: `staging/chatgpt/oxgate_research.md` (how each city got built, era by era, and ten details for Oxgate) and `staging/chatgpt/battle_creek_research.md`. Real places are references for how such a town works; none of their names, buildings or businesses go into the game.

## It moves to the river

walaby, 2026-12-14: "yeah move it to the river". Oxgate's town extent of 2026-12-12 (`tools/map_sections.json`, `town_extents`, `oxgate`: squares [-81, 59, -58, 78], a farming community) has no river and no railway, and a river city without its river is not the place it is modelled on. So the town goes to the river.

**The site, proposed** (to be drawn and agreed before the extents change): the main river's nearest reach to the old site runs north to south about x -1500, z 7300 to 8050, 60 m wide, on empty land outside the ring, about 5.5 km east of the old extent. The town on its **east bank**, as the model city stands on the east bank of a river flowing south. Country roads pass about 1.4 km off on every side (`row_4_1`, `row_5_2`, `col_-1_2`, `col_0_2`). The nearest rail line is about 7.7 km away (the Ditch Line and the Wendwater line): **a railroad has to come to it**, as the railroads made the model city.

**The old site gets a town of its own** (walaby, 2026-12-14: "we gotta put another town where oxgate used to be, maybe it could be like a champaign illinois idk"). Not decided, an idea to plan after Oxgate: a university town on flat prairie, modelled on Champaign-Urbana: a big state university with its quad and its research farms running straight into the corn, a flat street grid, a campus-town strip of cheap food and bars, two towns grown into one. The farmland, sale yard and grocer already on that site would fit it as the edge where the university's farms meet the town. It needs a name of its own.

## The plan, draft 6 (`art/map/plan_oxgate.svg`, `python tools/make_town_plan.py oxgate`)

walaby, 2026-12-14: "Yes, draft 6". Draft 5's town redrawn at the south-west site, fitted to what the map has there:

- **The town lies in the river's bend.** The river comes in from the north-east, passes 400 m north of the town, and turns south along its west side. Coming down the highway from the interstate, a driver crosses the river on a bridge at the town's north door.
- **Water Street is a mile road already on the map** (`col_-5_1`, x -8050). The river's new course is set 180 m west of it so the road stays dry and becomes the riverfront street, the riverside park between it and the water. (A first tracing of the bend put the river on top of this road.)
- **The highway is the strip** (`col_-4_2`, x -6450, four lanes): businesses on both sides through town, the mall and the hospital at its crossing with the national road, the fairgrounds where it leaves town on the south.
- **The national road is a mile road already there** (`row_5_1`, z 7950): the main street west of the highway, the main drag east of it.
- **The old village already on the map** (sixteen squares: the grocer, the sale yard, the paddocks) is kept whole as the market the north side grew round; the first railroad was drawn round it, and the streetcar-era shopping corner stands beside it.
- **Downtown is bigger**: it now runs from Water Street to the first railroad, 780 m, where draft 5's was 490.
- **The warehouse row of draft 5 is gone** (it lay between a county road and an interstate that are here one road); its yards stand by the highway bridge north of town.

Checked by script on the drawing's own numbers: the first railroad 20 m clear of every building and of the old village; everything 20 m or more back from the river's bank; no park or school across a mile road; no farmstead in a house grid; nothing but the body of houses over the old village; all 40 numbers on the map and in the legend, in order (42 since the services and the dump were added).

**The stopped-train trace** (asked for by ChatGPT's review; done by Claude on draft 6, by reasoning from the drawing, not yet driven in the game). The two railroads cut the town into four parts:

| Part | What is in it | Ways out that no train can block |
|---|---|---|
| **A**, north of the second line, north-west of the first | the north side, the old village, the cereal works, the land north of the tracks on the east side | Mill Street's subway under the second line, into C |
| **B**, north of the second line, south-east of the first | the east side between the two lines, the grain elevator | none: only level crossings (the highway and two mile roads over each line) |
| **C**, south of the second line, west of the first | downtown and the green, the glass works, the flats, the west bank by the bridge | the subway into A; the viaduct over the first line, into D |
| **D**, south of the second line, east of the first | the university, the Victorian quarter, the south side, the strip, the hospital, most of the east side | the viaduct into C |

- **A train stopped on the first line**, anywhere: A reaches the hospital by the subway, downtown and the viaduct, with no level crossing; the west bank and downtown reach it by Water Street and the viaduct; B crosses the second line, which is clear.
- **A train stopped on the second line**: A still has the subway; B crosses the first line into A and goes round by the subway and the viaduct, or uses whichever of its three crossings of the second line the train has left open (they are 1.6 km apart, so only a train longer than that shuts two at once).
- **Fire**: with a fire house in B, C and D (item 37, the third added by this trace), and the subway carrying C's engines into A, no single stopped train stands between an engine and any part of town.
- **What it does not cover**: both lines blocked at once leaves B with level crossings only (it has its own fire house, but its way to the hospital is shut until one train moves); and the viaduct is the one way between C and D that cannot be blocked, so it must take a fire engine and a truck.

**Still owed**: ChatGPT's MUTCD and Access Board section numbers checked against the documents before any becomes a check; and this trace driven in the game once the streets exist.

Numbered as in the drawing:

1. The river on its new course, 180 m wide: in from the north-east, round the town's north side, then south along its west side and off the map
2. The body of the town: one unbroken grid of single-family houses from Water Street to the highway, the oldest porch houses nearest downtown, small workers' bungalows to the north, a corner bar and a church every few blocks. Every block not marked otherwise is houses
3. The river flats, south-west: the poorest houses, on the low ground between the first railroad and Water Street
4. The east side, across the highway, the newer half of town: rows of single-family houses on a plain grid, out to the next mile road
5. By the highway bridge at the town's north door: warehouses, a truck stop, self-storage, a lumber yard, a scrapyard
6. 1816 · Downtown: the first street grid, from Water Street on the bank to the first railroad; the courthouse on its green; brick blocks of shops with flats above, their doors on the green, and one block in four now a parking lot, kept to the back streets
7. The riverside park, between the water and Water Street: a levee walk the length of downtown, a bandshell, a boat ramp
8. 1830s · The national road (the mile road already there): over the river on the old bridge, through downtown as the main street, straight across the highway, and east to the capital
9. 1849 · The canal, filled in long ago: its line along the bank is a trail from the north side into the riverside park, a dry dock's site marked
10. **Beepis**, the cereal works: the town's giant, from Water Street to the railroad just north of downtown; long brick mills, a water tower with the company's name, a smokestack seen from everywhere. A public street runs through it (36): a church, a car lot, a hydrant, the skyline behind
11. The old mill wing of the Beepis works, dark since the layoffs: broken panes, a faded sign
12. **Beepis**, the glass and bottling works south of downtown, between Water Street and the first railroad: furnaces, a bottling hall, a warehouse of empty bottles, sidings, the trucks' gate on the south
13. Beepis's head offices on the main street by the green, its free museum and factory tour
14. 1850s · The first railroad: from the capital over the river on its own bridge, on a diagonal through the east side and across the highway, round the old village, then through downtown at street level: a train stops traffic at every red tick
15. The second railroad, east to west over its own river bridge, between the works and downtown; the two lines cross on the flat at the station
16. The union station where the two lines cross, and the rail yards
17. The subway: Mill Street (36) dips under the second railroad here, so no train on it cuts the north side off from downtown
18. The Beepis grain elevator, on the highway and the railroad at the north of the east side: trucks turn in off the highway, stop at a small sampling booth, then the scale, unload under cover and leave by their own way; the staff walk in from the street behind
19. 1870 · The university, between downtown and the highway: brick halls, short streets, walks under old trees
20. 1900s · The second shopping corner, a ring of small shops beside the old village, where the grid's streets and a diagonal from the station meet, from the streetcar days
21. The Victorian quarter: the old money's big brick and frame houses with turrets and deep porches on brick streets, half of them flats and student rentals now
22. Postwar · The strip, on the highway through town: tall signs and uneven forecourts on both sides, apartments behind; and the mall at the crossroads
23. The old coke works' site by the tracks, cleared and fenced, waiting
24. The downtown arena, Beepis's name over the door
25. Parks: one in every neighbourhood (a ballfield, a playground, a shelter house), and the big city park on the east side with its pond; none of them across a mile road
26. Schools, one beside each neighbourhood park, a footpath through to each from the streets behind
27. The hospital, at the crossroads on the east side, its emergency entrance off the cross street behind it, clear of the shops' queue; medical offices round it, Beepis's name on one wing
28. The main drag, the national road east of the highway: the busiest businesses at the crossroads and at each mile road (gas, fast food, a hotel, car dealers), quieter stretches between (a bank, a grocery, a corner shop), the houses a block behind
29. The crossroads: the highway and the national road meet at signals, the busiest corner in town
30. The west bank: bottomland fields behind a levee, a small village where the bridge lands, farmland beyond it to the map's edge
31. The old cemetery on the road out of town
32. The county fairgrounds, on the highway at the south edge: a grandstand, a dirt track, livestock barns
33. The second college, small and technical, out the national road past the last houses
34. Farmsteads on the county roads beyond the town: a house, a barn and a machine shed every half mile, the fields between
35. Water Street and the viaduct: the mile road already on the bank runs the length of the town, and from its south end a street goes east over the first railroad on a viaduct to the highway. With a train stopped across Main, this is the way from the west bank and downtown to the hospital
36. Mill Street: the public street through the Beepis works from the north side to downtown, under the second railroad by the subway (17)
37. Three fire houses, one in each part of town the railroads divide (downtown, the university side, the east side north of the tracks), so no stopped train stands between an engine and a fire
38. Bridges: the national road's and the second railroad's over the river; the highway's, Water Street's, the next mile road's and the first railroad's over its northern reach; Bottom Road's over its western; the viaduct's span and the students' footbridge over the first railroad
39. The old village already on the map (the grocer, the sale yard, the paddocks): the market the north side grew round
40. The highway: the mile road with its own exit on the east-west interstate, made four lanes; free-flowing down to the bridge at the town's north door, then signals through town
41. The town's services, each in its district's detail drawing (added 2026-12-14, after the placement was agreed): the police station downtown, a block from the green; the flats' grocery and laundromat on Bottom Road; the town's water tower by the mall; the power substation at the viaduct's foot
42. The town dump, on the bottomland across the river, reached by Bottom Road's bridge (added the same day)

## Detail drawing 1: downtown (item 6), signed off (walaby, 2026-12-14: "Looks right")

`art/map/plan_oxgate_downtown.svg`, drawn by `python tools/make_town_plan.py oxgate_downtown` from the layout in `tools/plan_oxgate_downtown.py`; `python tools/plan_oxgate_downtown.py` runs its checks. The drawing has its own numbers, 1 to 24, which refer back to the plan's.

- **The grid is the map's own.** Streets run on the edges of the map's 100 m squares, so every downtown block is one square. From the river: Water Street (the mile road already there), First to Fifth Streets, Mill Street; from the north: Depot, Elm, Cherry, Main (the national road, already there), Court, Walnut, Poplar. Every street is 22 m from building to building, Main and Water Street included (item 516).
- **An alley down the middle of every block**, 6.2 m wide (a fire lane's 20 ft, IFC 503.2.1): deliveries, bins, the back stairs to the flats. Lots front the streets either side, about 38 m deep; shops leave an 8 m yard on the alley, Main's run back to it.
- **Main Street** is an unbroken wall of two- to four-storey fronts from Water Street to the tracks, shops below, flats above, 7.5 to 18 m wide each.
- **The courthouse green** is the block south of Main between Fourth and Fifth. Shops face it on all four sides: Main's on the north, Court Street's on the south, and on Fourth and Fifth the corner lots are turned so their doors open on the green. The bank (ten storeys) and Beepis's head offices stand on Main at its two north corners.
- **Market Road stays.** The map already has a road (`farm_town_link`) from the old village straight to the corner of Water and Main, and draft 6 did not draw it. It is kept as the farmers' road from the landing to the market, older than the grid, so it cuts the north-west blocks on a slant and their corners are wedge-shaped buildings. North of downtown it runs through the cereal works (item 10): **the works' detail drawing has to give it a way through or a bridge**.
- **Civic buildings**: city hall and the post office each on a block of their own with a lawn; the library on the Market Road block; the county building and jail across Court Street from the courthouse; the fire house on Walnut at Fourth; churches on back-street corners; the movie palace on Main; the newspaper and the hotel east of Mill Street by the station.
- **The freight row** between the second railroad and Depot Street: the old cereal warehouse (flats now), a brewery, the farm co-op's store off Market Road, the freight house; a team-track lane behind them along the railroad's land. The union station's door is at the end of Depot Street, the hotel's facing it.
- **Parking**: 23% of the built land, whole blocks and back halves on Elm, Cherry, Court and Walnut; none on Main and none facing the green.

**What it changes from draft 6** (carried into `plan_oxgate.svg` when it was signed off):

- Mill Street (36) and the subway (17) move 50 m west, to x -7450, the square's edge, so Mill Street is one of downtown's streets. It ends at Walnut, where the first railroad comes too near.
- The green moves 50 m west and south: draft 6 drew it across Main. It is now a whole block south of Main.
- Two more level crossings: Elm Street over the first railroad, to the university; and Market Road over the second, which is on the map already. Neither cuts a part of town off, because each part still has the ways out the stopped-train trace found.
- Beepis's offices (13) are on Main between Fifth and Mill, facing the green's north-east corner, not by the tracks.

**Checked by script** (`PLAN_DOWNTOWN: PASS`): Water Street, Main and Market Road lie where `region.json` has them; none of the map's blocks stand there today; no building or lot is in a street, alley or road, and none overlaps another; every building is 20 m clear of both railroads' centre lines; everything, the riverside park included, is 20 m back from the river's bank; every building has a street front, not an alley; every building's corners are within 45.7 m (150 ft, IFC 503.1.1) of a street or alley kerb; parking is 20 to 30% of the built land, none of it on Main or facing the green; every street crossing a railroad at grade is marked, and Mill Street goes under; all 24 numbers are on the map and in the legend, in order. Each check was shown to fail once, when the rule it guards was broken: the first run caught alleys through whole blocks, lots with no street to front, the station, the newspaper and two warehouses too far from a fire lane, and parking at 19%.

**Not covered**: the 150 ft rule is measured in a straight line, where the code measures along the way a firefighter walks; building heights are only the drawing's shading; the riverside park's bandshell and boat ramp are not drawn yet; nothing here has been driven or walked in the game.

## Detail drawing 2: the cereal works (items 10 and 11), signed off (walaby, 2026-12-14: "Looks right")

`art/map/plan_oxgate_works.svg`, drawn by `python tools/make_town_plan.py oxgate_works` from `tools/plan_oxgate_works.py`; `python tools/plan_oxgate_works.py` runs its checks. Its numbers, 1 to 20, are its own.

- **Where**: from Water Street to Mill Street's far side, from Oat Street (a new street on a square's edge, z 7050, the north side's houses across it) to the second railroad.
- **Two public roads run through and stay public.** Mill Street (36), from the north side to the subway and downtown. Market Road, the diagonal already on the map that downtown's drawing found crossing the works: the works grew up on both sides of the farmers' road, and Mill Street and Market Road meet at the works' gate. The works cross them by a conveyor bridge over Market Road (mills to packing) and a steam pipe over Mill Street (from the boiler house).
- **Grain in by rail, cereal out by truck.** A siding leaves the second railroad west of the Market Road crossing and runs into a receiving shed by Water Street, beside the grain bins. The mills (six storeys), the ovens' hall along the railroad, and the packaging hall in the wedge between Market Road and Mill Street follow in that order. The finished-goods warehouse's docks open on a truck court whose gate is on Water Street, the mile road, so no lorry needs a side street or the subway.
- **The old mill wing (11)** is two rows of long mills along Oat Street, dark, with the works' lane between them.
- **Beyond Mill Street**: the boiler house and the smokestack, the water tower, the church that would not sell (older than the works), a used car lot across from the gate, and staff parking on both sides of Market Road.
- **The works' own roads**, gated: the yard road from Water Street to the gate, the lane between the old mills, a cross road through the plant, and one beside the boiler house. All are 6.2 m, a fire lane's 20 ft.

**Checked by script** (`PLAN_WORKS: PASS`): Water Street and Market Road lie where `region.json` has them; none of the map's blocks stand there today; no building or lot is in a public road or a works road, and none overlaps another; every building is 20 m clear of both railroads' main lines (the first's leg north of the station included), the receiving shed alone standing over the siding; the siding crosses no road; everything is 20 m back from the bank; every building's corners are within 45.7 m of a road or works road; the truck court opens on Water Street and the warehouse's docks on the court; the level crossings are Water Street's and Market Road's over the second railroad, at the same points as in downtown's drawing; all 20 numbers are on the map and in the legend. Each check was shown to fail once: the first run caught the receiving shed 13 m from the main line, the truck court in a works road, and the ovens, the bins and the boiler house too far from a fire lane; a test run with the siding through the bins, the truck court moved off Water Street, and Mill Street crossing the railroad at grade failed the other three.

**Not covered**: the conveyor bridge's and the subway's clearance over the road (4.3 m for a lorry) is a number for the block, not checked here; the smokestack and water tower are drawn only as small footprints; the draft 6 drawing is not changed by this one (the works stay inside draft 6's rectangle, apart from Oat Street).

## Detail drawing 3: the glass works, the viaduct and the river flats (items 12, 35 and 3), signed off (walaby, 2026-12-14: "Looks right")

`art/map/plan_oxgate_flats.svg`, drawn by `python tools/make_town_plan.py oxgate_flats` from `tools/plan_oxgate_flats.py`; `python tools/plan_oxgate_flats.py` runs its checks. Its numbers, 1 to 20, are its own.

- **The glass and bottling works** fill the ground from downtown's fence to Viaduct Street, between Water Street and the first railroad. Bottles are made at the east end (batch bins on a siding off the first railroad, the furnace hall, the forming hall), filled in the bottling hall, and carried by a conveyor bridge over Second Street to the full-goods warehouse on the west. The cullet yard holds broken glass to melt again.
- **Second Street stays public through the works**, from downtown to the flats. Downtown's other streets end at the works' fence, as its drawing has them.
- **The lorries leave by the viaduct.** The truck court's gate is on Viaduct Street, on the level, west of the ramp: east over the viaduct to the highway, never into downtown.
- **Viaduct Street** runs level from Water Street to Second Street, then climbs at 1 in 20 and crosses the first railroad 7.0 m clear of the rails (8.2 m to the road), coming down east of the old coke works' site. No street meets it on the ramp; First and Second Streets meet it on the level.
- **The river flats**: 414 kit houses on 10 m lots, shotgun houses (5.2 by 17.3 m) and gable cottages (8.1 by 15.4 m), 5 m back from the pavement, an alley behind every row; 53 lots empty. The streets are the company's, named for the trade: Kiln, Sand, Flint, Lime, Ash, Cullet, Bottle, Soda, Potash, Furnace. Corner taverns and stores, two small churches, a school with its yard.
- **The lowest ground is left open**: a park and ballfield on Water Street, and a smaller one south of Bottom Road, so every house is within 400 m of one.
- **East of Second Street the blocks run to the railroad's fence**, the back yards on the track; Third Street runs only where there is room for it.

**What it changes from draft 6** (carried into `plan_oxgate.svg` when it was signed off):

- The viaduct's street moves 40 m north, from z 8790 to z 8750, a square's edge, and has a name.
- **Bottom Road** (`row_6_1`, z 9550) is a mile road already on the map that draft 6 did not draw: it crosses the first railroad at grade (x -7767) and needs a bridge over the river's west reach. One more level crossing and one more bridge. The stopped-train trace holds: it is another way between parts C and D, and no part depends on it.
- The flats run from Water Street to the railroad for their whole length, a little wider than draft 6's wedge.

**Checked by script** (`PLAN_FLATS: PASS`): Water Street and Bottom Road lie where `region.json` has them; none of the map's blocks stand there today; nothing is in a road, an alley or a works road, and nothing overlaps; every building is 20 m clear of the first railroad; the siding crosses no road and nothing but the receiving shed stands on it; everything is 20 m back from the bank; every house, tavern and church has its front on a public street at ground level, never an alley, a works road or the ramp; every building's corners are within 45.7 m of a road at ground level; the viaduct is 7.0 m clear over the rails with ramps no steeper than 1 in 20 and no street meeting a ramp; the truck court's gate is on Viaduct Street on the level and the warehouse's docks are on the court; Bottom Road's is the only level crossing, and it is marked; a park lies within 400 m of every house; all 20 numbers are on the map and in the legend. Each check was shown to fail once: the first run caught houses standing in Third Street, 65 houses with no street reaching them, and the batch bins too far from a fire lane; test runs with the viaduct a metre low, a park removed, the siding through the forming hall, the truck court up on the ramp and the blocks run 12 m nearer the track failed the rest.

**Not covered**: the flats' flood level against the levee's height (the land's heights are not drawn yet); the 400 m is a straight line, not a walk; the viaduct's east ramp lands outside this drawing, in the Victorian quarter's.

## Detail drawing 4: the Victorian quarter and the arena (items 21 and 24), signed off (walaby, 2026-12-14: "Looks right")

`art/map/plan_oxgate_quarter.svg`, drawn by `python tools/make_town_plan.py oxgate_quarter` from `tools/plan_oxgate_quarter.py`; `python tools/plan_oxgate_quarter.py` runs its checks. Its numbers, 1 to 16, are its own. It covers the ground east of the first railroad from Main Street down to Viaduct Street, out to Eighth Street.

- **The quarter** is twelve blocks from Main to Oak Street between Sixth and Eighth Streets, less one that is its park: 87 big houses (12 by 17 m) on 20 m lots, 8 m of lawn to the street, a carriage house on the alley behind every one. 51% are flats and student rentals now; the houses are the same, the use differs. The grandest face Main. A stone church stands on Court Street.
- **Its park** is a whole block between Walnut and Poplar, College Avenue and Seventh: old trees, an iron fence, a bandstand.
- **College Avenue** runs north across Main to the university.
- **South of Oak Street** the older porch houses run down to Viaduct Street: 144 of the kit's foursquares, bungalows and farmhouses on 14 m lots, a garage on the alley behind two in three.
- **Between Sixth Street and the tracks**: a short row of shops on Main by the crossing, the arena with its plaza toward Main and its parking across Walnut Street, a lumber and coal yard, the old coke works' site (23), and a filling station at the viaduct's foot.
- **The viaduct's east ramp** comes to ground 201 m west of Sixth Street, so every street from Sixth east meets Viaduct Street on the level.

**What it changes from draft 6** (carried into `plan_oxgate.svg` when it was signed off): the quarter is four blocks by three on the grid, larger than draft 6's rectangle and a block further east of the tracks; the arena sits a little north, between Court and Walnut Streets; and **Main Street is straight here**, as the map's road is: draft 6 drew a bend east of the crossing that the map does not have.

**Checked by script** (`PLAN_QUARTER: PASS`): Main Street lies where `region.json` has it; none of the map's blocks stand there today; nothing is in a street or alley, on another building or in the park; every building is 20 m clear of the first railroad; every house, shop and church has a street front; every building's corners are within 45.7 m of a street or alley; the quarter has at least 80 big houses, a carriage house for each, and 40 to 60% of them flats; big houses face the park; the park is within 600 m of every house; the viaduct's ramp ends before Sixth Street, at the place the flats' drawing puts it; Main's is the only level crossing, at the same point as in downtown's drawing; the arena's parking is beside it and larger than it; all 16 numbers are on the map and in the legend. This layout passed on its first run, so each check was broken once to prove it: houses run back over the alleys, the arena moved toward the track, Court Street cut short, every flat turned back into one house, a house put in the park, the ramp made gentler so it overran Sixth Street, and the arena's parking shrunk all failed as they should.

**Not covered**: the big houses are one footprint; their models (turrets, porches) are not made yet: they are in Gemini's pack now; whether the arena's parking is enough for its seats is not worked out.

## Detail drawing 5: the university (item 19), signed off (walaby, 2026-12-14: "Looks right")

`art/map/plan_oxgate_university.svg`, drawn by `python tools/make_town_plan.py oxgate_university` from `tools/plan_oxgate_university.py`; `python tools/plan_oxgate_university.py` runs its checks. Its numbers, 1 to 16, are its own. It covers the ground between the first railroad and Eleventh Street, from the second railroad down to Main.

- **The campus** is ten of the map's squares: Sixth to Tenth Street, Station Street to University Avenue. **No car crosses it.** Elm, College, Seventh, Eighth and Ninth stop at its edge and go on as walks under the old trees: Elm's old line from end to end, and three cross walks. Each walk is 6.2 m, a fire lane with bollards.
- **College Avenue ends on Old Main.** The avenue comes north from the Victorian quarter, crosses Main, and stops at University Avenue in front of Old Main's door; the quad lies behind it.
- **The halls**: the library and the student union, the science hall and two lecture halls, four dormitories and their dining hall, the chapel, the president's house (offices now).
- **North of Station Street**, along the second railroad: the heating plant with its coal yard on the track, the field house, the stadium and its grandstand, a parking lot.
- **The students' footbridge** goes from the union station's forecourt over the first railroad to Station Street. **Elm Street** is the way in by car from downtown, over the first railroad at grade; it ends at Sixth Street.
- **Campus town**: 48 shops on Main's north side, each 7.5, 12 or 15 m wide, the widths of the three kit shop fronts in Gemini's pack. Behind them on University Avenue, and east of Tenth Street, 56 kit houses let to students.
- **The fire house (37)** is on University Avenue at Tenth.

**What it changes from draft 6** (carried into `plan_oxgate.svg` when it was signed off): the campus's rectangle moves onto the grid (50 m further west, to Sixth Street); the fire house moves from Eleventh Street's side to the corner of Tenth; the footbridge is new. No new level crossing.

**Checked by script** (`PLAN_UNIVERSITY: PASS`): Main Street lies where `region.json` has it; none of the map's blocks stand there today; nothing is in a street, alley or walk, on another building or on the quad or the field; every building is 20 m clear of both railroads; every house, shop and the fire house has a street front; every building's corners are within 45.7 m of a street, alley or walk; no public street crosses the campus; Old Main is centred on College Avenue's line with nothing between it and the avenue's end; the quad is at least a tenth of the campus (14%); every shop is one of the kit's three widths; the level crossings are Main's and Elm's, at the same points as in downtown's drawing; the footbridge crosses the first railroad and starts at the station; all 16 numbers are on the map and in the legend. The first run caught Main's crossing counted twice where the track bends on it. The layout otherwise passed, so each check was broken once to prove it: a street through the campus, Old Main moved off the avenue, the quad removed, the heating plant on the track, a shop width the kit lacks, Station Street over the track at grade and a footbridge that stops short all failed as they should.

**Not covered**: the footbridge's height and stairs (7 m clear of the rails, and a ramp or lift for a wheelchair) are for its own model; the stadium's size against a real field is not worked out; the rail yards north of the second railroad (16) are another drawing.

## Detail drawing 6: the crossroads (items 29, 22 and 27), signed off (walaby, 2026-12-14: "looks good")

`art/map/plan_oxgate_crossroads.svg`, drawn by `python tools/make_town_plan.py oxgate_crossroads` from `tools/plan_oxgate_crossroads.py`; `python tools/plan_oxgate_crossroads.py` runs its checks. Its numbers, 1 to 14, are its own. It covers Eleventh to Seventeenth Street, from the second railroad down to Maple Street.

- **The highway** is four lanes, 40 m from building line to building line, **with no raised median**: walaby, 2026-12-21, "the main thoroughfares should probably not have medians so people can turn left and right", with one boulevard on a scenic way through town. The drawing still shows a median; its 5 m is a turning lane. **Three signals, 300 m apart**: Station Street, Main (the crossroads) and the mall's drive. Every other side street meets it without a signal, and you can turn left or right at it. People cross at the signals.
- **The strip**: eighteen pads, nine a side, a business on each (gas stations on two corners of the crossroads, a motel, fast food, a car dealer, a diner, two short strip malls, a car wash, used cars), each with its forecourt to the highway and no two set back the same (15 to 30 m). **A pad within 60 m of a signal has no driveway on the highway**: it is entered from its side street or the back street. The other rows share one driveway each, six in all. Every pad also opens on the back street behind it (Twelfth or Thirteenth).
- **Flats behind the strip** on Eleventh and Twelfth Streets, three storeys; Main's shops west of Twelfth at the kit shop fronts' widths.
- **The hospital**, north-east of the crossroads: five storeys, the wing with Beepis's name on it, car parks toward University Avenue. **Its emergency entrance is on Station Street, behind it**: an ambulance leaves the highway at Station Street's signal, 325 m from the door, and never meets Main's queue. Medical offices across Station Street; a clinic and a nursing home east of Sixteenth.
- **The mall**, south-east: one long building, 240 by 110 m, a ring road round it, entered from the highway's third signal by Mall Drive and from Court Street. Its parking holds about 3,170 cars where its shops need about 1,190: built for a boom, half of it empty, and the far lot is where the carnival sets up.
- **The main drag's first blocks** on both sides of Main east of the highway: a hotel, a bank, restaurants, a tire centre, a furniture store, their parking to the road.
- **The second railroad crosses the highway at grade** 190 m north of Station Street's signal, as draft 6 marks it: the one place a train stops the highway.

**What it changes from draft 6** (carried into `plan_oxgate.svg` when it was signed off): the hospital's and the mall's rectangles move onto the grid, and the mall's takes in its parking, down to Maple Street. Nothing else moves.

**Checked by script** (`PLAN_CROSSROADS: PASS`): the highway and Main lie where `region.json` has them; none of the map's blocks stand there today; nothing is in a road, a drive or an alley, and nothing overlaps; every building is 20 m clear of the second railroad; every building's corners are within 45.7 m of a road or fire lane; the highway's signals are at least 300 m apart and Main's is one of them; no driveway is within 60 m of a signal or 45 m of a side street; all eighteen pads open on a back street and every business stands on its pad; forecourts are at least 14 m and of at least six different depths; the emergency door is on Station Street, on the emergency wing, at least 100 m from the highway, which has a signal there; the mall's parking meets 4.5 spaces per 100 m² of shops; Main's shops are the kit's widths; the level crossing is where draft 6 marks it; all 14 numbers are on the map and in the legend. The first run caught Main's shops running 10 cm into their alley. The rest was broken on purpose to prove the checks: a fourth signal 100 m from the crossroads, a driveway 50 m from a signal, the ambulance door at the highway's corner, a mall needing three times the parking, a 5 m forecourt, a shed too deep for its pad, the track moved onto the north row, and a row's pads removed all failed as they should.

**Not covered**: the signals' timing and the queue at the crossroads are for the game's traffic, not a drawing; the hospital's own parking against its beds is not worked out; the 4.5 spaces is a planner's rule of thumb, not a code; the map's highway is two lanes today, and widening it to four is a change to the map, a section at a time.

## Pavements: every street's cross-section (walaby, 2026-12-14)

walaby, shown the sixth drawing: "we're getting sidewalks in these right?" They were not drawn: each street was only a width from building to building. Now every public street in all six drawings has a cross-section, drawn (the roadway dark, a pavement each side light) and checked (`a pavement on both sides`, in each drawing's checks: every public street has a section that fills its width, and no pavement is under 1.5 m, room for two wheelchairs to pass). The narrowest pavement is now Market Road's 2 m; every grid street's is 4 m.

| Street | Building to building | Roadway | Pavement, each side | Verge, each side |
|---|---|---|---|---|
| The highway | 40 m | 27 m: four 3.5 m lanes, a 5 m turning lane between them, two 4 m shoulders | 2.5 m | 4 m |
| Main Street, Water Street, every other street, Viaduct Street | 22 m | 14 m: two lanes, parking both sides | 4 m | none |
| Market Road, a country road through town | 18 m | 11 m | 2 m | 1.5 m |

**The ordinary street is the game's own** (Windows 303): building the first block showed the game puts a 14 m roadway and two 4 m pavements between two blocks, 22 m from lot to lot, where these drawings had 18 m. All six are redrawn to 22 m, so a block's lots are 78 m across, not 82: eight 9.75 m lots a row in the flats (397 houses, where there were 414), 42 shops in campus town (48). Alleys, the works' roads and the campus walks are one shared surface with no kerb. The viaduct's ramps at 1 in 20 are no steeper than a pavement may be without becoming a ramp with landings. The numbers are in `tools/plan_oxgate_downtown.py` (`SECTIONS`). The 1.5 m is this plan's own floor; the federal accessibility guidelines' figures have still to be checked against the document before any is quoted as a rule.

**Main and Water Street at the game's width too** (item 516, Windows 315): ChatGPT measured both mile roads in the game (`staging/chatgpt/oxgate_mile_roads.md`): a two-lane country way, 14 m of asphalt between two blocks and a 4 m walk each side, 22 m from lot to lot, the same as every other street. The drawings had Main at 24 m (trees and lamps in a 2 m verge) and Water Street at 20 m. Both are 22 m now, and every lot that fronts them takes its edge from the width (`WATER_EAST`, x -8039; `MAIN_N` and `MAIN_S`, z 7939 and 7961), not a number of its own. Main's verge of trees and lamps is gone from the drawing; the game draws none either. Opposite the houses, Water Street has no walk on its west side in the game: a block there would supply it. The highway stays 40 m: two lanes in the game today, the 40 m held for the four-lane design, which is a design of its own.

## Junctions and crossings (walaby, 2026-12-14: "Junctions and crossings"): in all six drawings

The rules are one file every drawing shares, `tools/plan_junctions.py`. A street has a class: **A**, a mile road (Main, Water Street, the highway); **B**, a street that carries traffic through a district; **C**, local. The control at a junction follows from the classes that meet there:

| What meets | Control |
|---|---|
| A with A or B | signals |
| B with B | an all-way stop |
| A or B with a local street | the local street stops |
| two local streets, four ways | an all-way stop downtown, where buildings hide the corner |
| two local streets, a T | the street that ends stops |
| junctions under 45 m apart | one junction with one control: signals if any would have them, else an all-way stop |

Marked crossings are on every leg of a signal or an all-way stop and on each stopped leg elsewhere, two kerb ramps at every corner. A railroad crossing at grade has gates and flashing lights on both approaches; nothing joins the street within 30 m of the track, so a lorry (22.4 m) can stand clear; a signal within 61 m (the traffic manual's 200 ft, its section still to be checked against the document) is tied to the gates.

**Downtown** (`plan_oxgate_downtown.svg`, redrawn): 48 junctions. **5 signals**: Main at Water Street (with Market Road, five ways), at Second, at Fourth (the fire house's street) and at Mill; and Water Street at Elm. **14 all-way stops**, two of them where Market Road's slant makes one junction out of three: First, Cherry and Market Road; Second, Elm and Market Road. Six ways each, a flashing red light over the middle. **29 two-way stops.** 127 marked crossings. Four level crossings with gates: Main and Elm over the first railroad, Water Street and Market Road over the second; Mill Street goes under.

- **What it found**: the freight row's back lane crossed Market Road 15 m from the second railroad's crossing, so a lorry turning out of it would stand on the track. The lane now stops either side of Market Road.
- **Downtown's B streets** are Second (to the flats), Fourth (the fire house), Mill (the north side), Elm (the university) and Market Road.
- **Checked by script** (in `PLAN_DOWNTOWN`): every junction has a control; no two junctions are under 40 m apart unless made one; signals stand only where a mile road is, and never under 150 m apart on one road; every junction has a marked crossing; nothing joins a street within 30 m of a level crossing. Each was shown to fail: the three-in-one junctions left apart, a signal at Fifth 100 m from its neighbours, a junction with no crossing, one with no control, and the lane as it was.

**The other five** (walaby, shown downtown: "Yes, do the rest"), each redrawn and checked by the same rules, away from downtown a local street's four-way junction being a two-way stop:

| Drawing | Junctions | Signals | All-way stops | Level crossings, with gates |
|---|---|---|---|---|
| The cereal works | 4 | none | Mill Street and Market Road, at the works' gate | Water Street and Market Road over the second railroad |
| The glass works and flats | 46 | Water Street at Viaduct Street and at Bottom Road; Second Street at Bottom Road | Second Street and Viaduct Street, where the works' lorries turn | Bottom Road over the first railroad |
| The Victorian quarter | 36 | Main at College Avenue | College Avenue and Viaduct Street | Main over the first railroad |
| The university | 17 | Main at College Avenue | none | Main and Elm over the first railroad |
| The crossroads | 46 | the highway at Station Street, Main and Mall Drive, as its own drawing set them | none | the highway over the second railroad |

Nothing joins a street within 30 m of any crossing (the nearest is Sixth Street, 61 m from Elm's), and no signal is within 61 m of one, so none needs tying to the gates. At Elm and Sixth it is Sixth Street that stops, so a car coming off the crossing is never held on the tracks. These five passed on their first run; the rules' checks were proved on downtown.

**Kept to scale** (walaby, the same evening: "remember its to scale ok, it has to have the vibe and give the feel"). Oxgate is a town at about half its models' size. A drawing shows what someone standing on the street would notice was missing (a pavement, a stop sign, the gates and bells at the tracks, a lamp), not everything a city engineer files. The list below is to be worked down by that test, not ticked off whole.

## The police station and the town's services (walaby, 2026-12-14: "Police and town services"; shown the five sites: "They feel right")

Oxgate had three fire houses and a county jail, and no police station; nowhere in the flats to buy a week's food; no water tower but the company's. Placed now, each in the drawing where it stands, each a place a player can go:

| What | Where | Why there | Its check |
|---|---|---|---|
| **The police station** (the city's) | downtown: the whole block between Fifth and Mill, Court and Walnut, a block from the green, 158 m from Mill's signal on Main | beside the county's building and the fire house; the game already has this block built (`mods/base/blocks/police_station.tscn`), and it fills exactly one of the map's squares | one station, inside one square, within 200 m of a signal on Main, and the block scene exists |
| **A grocery, a laundromat on its end** | the flats: on Bottom Road between First and Second, at Second Street's signal | a mile road and a signal for the delivery lorry, and the middle of the flats' length | the furthest house is 733 m away (800 allowed); its lot is at a signalled corner and at least the store's size |
| **The town's water tower** (the kit's) | the crossroads: the corner of the mall's far lot | the town's name on its tank, read from the highway; the city bought a corner of a lot nobody parks in | one tower, wholly inside the mall's lot, within 500 m of the highway |
| **The power substation** | at the viaduct's foot, west of Sixth Street | between the two works it feeds, its lines along the railroad; 130 m from the nearest house | a fenced yard on Viaduct Street at ground level, 30 m or more from any house, 20 m from the track |
| **The town dump** | the bottomland across the river, by Bottom Road's bridge (the plan's item 42, on the main drawing only) | out of town, downwind, on a mile road | none yet: the west bank has no detail drawing |

Downtown's parking falls from 23% to 21% of the built land with the police station's block, still inside the check's 20 to 30%. Each new check was shown to fail: no police station, the grocery at the flats' far end, the tower in the highway, the substation among the houses.

**Left out on purpose, by the scale test**: a sewage works, a water works building and the city's garage. A player would not miss them; any can be added as a place if a story wants one. **Still owed here**: a grocery for the north side, when that district is drawn.

## What the detail drawings do not show yet

walaby, 2026-12-14, on finding the pavements missing: "what else are we leaving out". The six drawings show streets, lots, buildings, parking, railroads and parks, and nothing else. An honest list of what a town plan has that they do not, none of it drawn or checked:

- **Along every street**: street lamps, street trees, fire hydrants, street-name signs, the poles and wires in the alleys, where parking is allowed, where the rain goes (drains; the flats are the lowest ground).
- **Getting about without a car**: bus routes and stops (the game has a bus), a bus depot, bike routes, the footpaths through to schools and parks that the plan's own text promises.
- **Buildings**: where each front door is; how tall each is, beyond a shade of colour; what each shop sells and who is in it at eight in the morning; houses' driveways, fences and back yards.
- **The land**: heights. The levee, the river's banks, the subway's dip, the viaduct's embankments, whether the flats flood.
- **Whether the numbers add up**: homes against jobs at the two works, school places against houses, parking at the hospital and the arena.
- **Districts not drawn at all**: the north side and the old village, the second shopping corner, the rail yards, the grain elevator, the east side, the south side, the main drag beyond its first blocks, the north door's yards, the fairgrounds, the second college, the west bank, the riverside park's bandshell and boat ramp.

## How the plan got here: drafts 1 to 5, at the old river site

Drafts 1 and 2 laid the eras out but did not feel like either model city (walaby, 2026-12-14: "does this feel representative of a town the size of battle creek or terre haute?"). What draft 3 changes: the river is **Wabash-wide** (his word: "wabash wide"; 180 m where the map has 60); the body of the town, grids of single-family houses, fills the land between the river and the interstate, with his east side beyond it as the newer half; the strip runs along the national road out to the interstate's exit, the mall there; there are **two railroads** crossing on the flat at the station, at street level through town, with one underpass so a stopped train never cuts a neighbourhood off (ChatGPT's Decatur study, `staging/chatgpt/decatur_research.md`); the grain elevator sits between the county road and the interstate with its own truck loop (the same study caught draft 2's elevator drawn across the road); the everyday landmarks are placed; and the town shows its losses: a dark wing of the Beepis works, the coke works' cleared site, a downtown where one block in four is a parking lot. A small airport lies further east, off the drawing.

**Draft 4** (walaby, 2026-12-14, of draft 3: "starting to feel more like it, but the space is still empty. does it feel like a town that size yet? I dont think so"): no blank land inside the town. One unbroken grid of houses is the base, from the river to the county road and from z 5650 to 9950, and every block not marked otherwise is houses; the strip between the county road and the interstate is warehouses, a truck stop and yards; the east side runs out to the next mile road. The built area is now about 4.7 by 4.3 km (5.8 km with the west bank), roughly half the model cities' width.

**Draft 5: draft 4 after its review** (walaby, 2026-12-14: "scrutiinize chatgpts response to your review. ensure we are following the design rules"). ChatGPT reviewed draft 4 (`staging/chatgpt/oxgate_review.md`): hold the detail drawings, because a train stopped across Main left no way from the west bank to the hospital. Claude checked its findings against the map's own numbers; these were right, and draft 5 mends them:

- **The drawing tool had two faults.** A way's point on a bridge or ramp is [x, z, height] and the tool read the height as z, so 27 bridge points were drawn off the sheet and the mile roads seemed to stop at the interstate (they cross it on bridges); and every square was drawn 50 m east and south of where it stands. Both mended, for every town's drawing.
- **The interstate is at x 325 to 372 here**, not about 440 as draft 4 assumed: the elevator, the warehouses and the fairgrounds were drawn across it. All now stop at x 270.
- **The first railroad ran through the Road Stop, the arena and the corner of the Beepis offices.** It now comes in beside the interstate clear of the Road Stop and crosses it on a bridge; the arena and the offices moved; the flats lie wholly on the river side of the track.
- **The subway led into the factory.** Mill Street (36) is now a public street through the works to it.
- **A train stopped across Main cut downtown and the west bank off from the hospital.** River Road and a viaduct over the first railroad (35) give the way round, and there is a fire house on each side of that railroad (37). Still owed before any detail drawing: tracing every neighbourhood's trip to the green, the hospital and a fire house with a train of the intended length stopped in the worst place on each line.
- **The riverside park was half in the water** at the river's new width; it and both works now stand 20 m or more back from the bank. Widening the river is a change to the map's heights, not to a line's width.
- **A farmstead, a school and the big park sat on a county road** inside the east grid. Moved.
- **The strip ran to within 22 m of the ramps.** It now ends 100 m short, with shared entrances near them; the hospital's emergency entrance is off its own cross street.

Six checks, run by script on the drawing's own numbers ( the first railroad clear of every building, nothing in the interstate's reserve, no park or school across a mile road, the park, works and flats on dry land, no farmstead in a house grid, the railroad clear of the Road Stop), pass on draft 5.

**Against the design rules**: the review itself keeps them (it stayed in its own folder, reopened nothing walaby had decided, cited the project's lessons file for the cost, and its three routines for quiet districts are not missions). Two cautions: its MUTCD and Access Board section numbers have not been checked against the documents, and must be before any becomes a check; and its fire station "at square (1, -2)" was not found in the map's cells. One thing neither review raised: Oxgate's north edge is about 2.2 km from the capital's ring road, so from the air it may read as the capital's southern suburb, where its models are cities standing alone. That is walaby's to weigh.

The national road: the mile road `row_5` ends at x -3250 west of the river and begins again at x -50, a gap of 3.2 km with the river in it (an earlier draft of this page said it stopped on both banks: wrong); the plan's road and bridge fill that gap. The interstate has its interchange on that road already.

Draft 5's own numbered list and drawing are in this file's history (`git log -p docs/towns/oxgate.md`); draft 6 below replaces them.

**One company: Beepis** (walaby, 2026-12-14: "lets make them the same company for simplicity", then "lets call it beepis because thats funnier"). Beepis makes the cereal and the soda and bottles it in its own glass, and its name is on the arena, a hospital wing and the park.

## It moves to the south-west corner (walaby agreed, 2026-12-14)

Told Oxgate's north edge is 2.2 km from the capital's ring: "Move it further". It cannot go further along its river (the town ends 450 m from the map's south edge), so Claude sketched draft 5's town moved 6.4 km west on the same mile roads into the south-west corner, the river bent to reach it. walaby: "its funny cuz yesterday I was thinking of bending the river this way, should have just done it then. yeah I think the changes youve made are better, that way the farmland is against the barrier. also you don't need that red highway, you just need the road right to the left of it that already has its own highway exit. make that the four lane interstate."

The sketch is `art/map/plan_oxgate_move.svg` (`python tools/make_town_plan.py oxgate_move`):

- **The river** below the capital bends west across the country, then south past the town and off the map, 180 m wide. Nothing is built on the reach it gives up.
- **The highway** is the mile road already there, `col_-4_2` (x -6450), which has its own exit on the east-west interstate, made four lanes: free-flowing from the exit to the town's edge, then signals and the strip through town (a true interstate could carry no driveways), crossing the national road by downtown. It takes the place of both the county road and the interstate of draft 5, so the warehouse row between them goes and the houses reach the highway on both sides.
- **The national road** (the mile road at z 7950, already there through the town) runs east to the capital's interstate, its 3.2 km gap filled.
- **The old village** already on the map is the north side's oldest corner.
- **Farmland** lies between the town and the map's edge on the west and south.
- **Room is left at the old river site** for the university town on the prairie.

The nearest corner is 3.1 km from the ring where it was 2.2, and downtown 7.5 km out where it was 4.6.

**Owed next**: before any building, the map's change, the river's new course and its land heights, a section at a time, with a bridge wherever it crosses a mile road.

## How the house grids are built (walaby, 2026-12-14)

"I dont have a problem with some repeating houses because kit homes were and are still a thing", so long as they differ in colour. So a neighbourhood is a few kit-house models repeated (`art/kit_*.py`: bungalow, ranch, foursquare, farmhouse, and more to come), each copy given its own siding and roof colour from a list in a data file, some with a garage or a shed behind; the choice comes from the house's place, so the host and every guest see the same house on the same corner. The game already colours each copy of a repeated model this way for trees and boulders (`core/blocks/dress.gd`); doing it for a house's siding and roof alone is a builder's item, not yet queued. The kit's houses already name their siding, roof and trim apart, and Gemini's pack now holds every house to those names.

## The Wend's bend, Oxgate's island and the Wend Line to Port Accord: draft 1, the drawing only (item 777; not signed off)

walaby's proposal (2026-12-20 21:56): bring the Wend south-west from Lowside and fit Oxgate to its bend by the Crossroads and Gully's; a second channel leaves the Wend and rejoins it downstream, so the old centre sits on an island reached by bridges; an old railway follows the river's bends from Oxgate Union Station to Port Accord Yards with no stops. `art/map/plan_oxgate_wend.svg`, drawn by `python3 tools/make_town_plan.py oxgate_wend` from `tools/plan_oxgate_wend.py`; `python3 tools/plan_oxgate_wend.py` runs its checks (`PLAN_WEND: PASS`; in the sweep as `plan_wend`). Its numbers, 1 to 11, are its own. **Nothing in the game changes**: `region.json`, `make_region.py`, `make_map.py` and every block are untouched, and the lines' `inputs()` (a river's centre line and width, a line's run with its heights, in `region.json`'s shapes) is read by nothing until walaby signs this off.

**How it was fitted.** The course is placed against the six signed detail drawings, not over them: every building and lot in all six stays dry and 20 m or more back from a bank. That decides the island. No channel fits between downtown and its neighbours (the works are 44 m from downtown across the second railroad, the university 75 m across the first), so a ring round downtown alone would cut a signed drawing. The ring goes round the outside of all six instead: the island is the old centre with the districts that grew round it, 6.7 km².

- **The Wend** (1, 2), 180 m: it leaves its present course at (−840, 1450), south-west of Lowside and below the ferry, and runs south-west across the farms, 12.6 km. It comes down past the Crossroads 100 m off the game's built east-edge blocks (a first course 250 m further west drowned seven of them, `oxgate_edge_e1` to `e7`, and the ferry meet: the check found them). It bends west round the south of the mall and the Victorian quarter, then south between the quarter and the flats, and is met by the second channel before it leaves the map.
- **The second channel** (3), 120 m, 6.5 km: it leaves the Wend at the bend's head, runs north of the old village (40 m off it), down the west side of downtown centred at x −8200, so its east bank is the x −8140 that the riverside park, the works and the flats were drawn to, and rejoins the Wend at the south.
- **The Wend Line** (6), 10.9 km, no stops: from Union Station (−7270, 7540) north-east through the rail yards, over the channel at its mouth, then along the Wend's north-west bank 170 m from its centre, up the present river's west bank 450 m back, and into Port Accord Yards (−1690, −790). It never crosses the Wend itself. 450 m because the river's own road bridges stand only 4.8 m above the water and the track cannot pass under their ramps; that far back they meet it on the ground.
- **Bridges** (5): 18. Three are the railway's: over the channel (8 m deck, 6 m for a launch); over `row_4_1`, which meets that bridge's ramp; and the east-west motorway carried over the line (11 m, 7 m for a train), a change to the motorway's own section. The ring road already passes over it at 17.5 m. Fifteen carry roads and the draft-6 railroads over the new water: 9 m clear on the Wend (a towboat), 6 m on the channel.
- **Given up** (10): the present course below Lowside, and draft 6's northern reach.

**Checked by script** (`PLAN_WEND`):
- the six drawings' 1,515 buildings and lots 20 m back from a bank;
- the old centre ringed by water, every downtown building on the island (a flood fill from the courthouse green that must not reach the frame);
- the hospital, its door (−6125, 7661), Station Street from the highway's signal to that door, and the fire lane at z 7775, all 20 m clear of water and track;
- the railway 20 m clear of every building;
- curves no tighter than 400 m (the tightest is 860 m);
- grades no steeper than 1 in 100, level for 300 m at both ends, and every road it meets either level with it or with room under (4 level crossings);
- boat clearance under every bridge;
- none of the map's blocks under the new water;
- every map section it crosses listed in the build order;
- the 11 numbers on the map and in the legend.

**Made faults**: the railway's bridge 3 m too low (`--break=low_bridge`) fails the clearance; a channel cut through the Crossroads (`--break=hospital`) fails the setbacks, the hospital's access, the blocks under water and the grades.

**Build order**, a section at a time, the water dug from its mouth upward so nothing is opened until what is below it is there (Gemini to slice):

1. `oxgate`: the channel's north arm past the old village and its bridges, the smallest piece, where the bank and bridge rules are proved.
2. `country_south_west`: the rest of the channel, the Wend's new course from its mouth up, every road bridge; then the line from the channel's mouth up the Wend's bank. Most of the work: it needs slicing.
3. `inside_ring`: the Wend opened at Lowside and the present course below closed; the line up the west bank.
4. `ring`: the line under the ring road's own bridge.
5. `east_west`: the east-west motorway carried over the line.
6. `west`: the line's last stretch and Port Accord Yards.

**Not checked, and owed**:
- The map's land heights are not read: the banks are taken as 2 m above the water everywhere.
- The road bridges' decks are set by the same rule the check tests, so that check proves the rule is applied, not a design.
- No ramp length is worked out for a road bridge.
- The draft-6 railroads' own grades over their new bridges are not checked.
- The Crossroads' built east edge now faces the river across 100 m, which nobody has looked at in the game.
- Lowside itself is untouched, and the ferry meet keeps its river.
- The drawing was checked by script, and no picture of it was looked at on the Mac.

## The ground: terrain and water before anything else (2026-12-21; a study, nothing decided)

walaby, 2026-12-21 21:39: "maybe the best place to start is with the terrain changes?" `python tools/plan_oxgate_ground.py --draw` lays item 777's Wend and second channel into the game's own height grid by the generator's rules.

![Today, with a gorge, with a valley, and with the water held up](../../art/map/oxgate_ground.png)

**The town stands about 30 m above the sea, and every river on the map lies at 0 today.** Item 777 took the banks as 2 m above the water and did not read the heights. So there are three ways:

| | Gorge | Valley | Water held up |
|---|---|---|---|
| What happens | the land stands as it is and drops about 30 m to the river | the land slopes down over 900 m, the generator's own rule for a river | the river round the town is held at 22 m, as the reservoir is held at 30, and comes down to Lowside in four rapids |
| Built blocks lowered by over 1 m | none of 119 | 107 of 119, by up to 28 m | none of 119 |
| Main at Water Street | 29 m, as today | 3 m | 29 m, as today |
| Hospital's ambulance door | 32 m, as today | 21 m | 32 m, as today |
| Main's bridge over the Wend | 370 m, level, 30 m above the water | 515 m, 11 m above it, ramps at 1 in 20 | 370 m, 11 m above it, a 2 m hump over the town |
| Water Street's riverside, by z 7650, 7950, 8250 | 70 m wide, climbs 29 m: a cliff, not a park | 36 m wide, climbs 3 m | 52 to 54 m wide, climbs 7 m |
| Getting down to the water | the landing of Windows 635 | anywhere | anywhere |
| The channel where it is narrowest, 2 m deep or more | 35 m, by (-5705, 6450) | 75 m | 55 m |
| Boats from Lowside | come up to the town | come up to the town | up and down the rapids: tried on a trial slope (Windows 639), not on this river |
| The railway at 1 in 100, clear of every road | within 15 m of the ground | within 24 m | within 14 m |

A slope over 400 m was tried too, and is the worst of them: blocks would fall up to 15 m from corner to corner.

**What holding the water up costs.** The town's water would then stand above Lowside's, so it runs from Oxgate down to Lowside, the other way from walaby's proposal, and the present river below Lowside has to stay open to carry it off (777 closes it). The four rapids climb 5, 5, 6 and 6 m at 1 in 25, from (-1669, 2170), (-3020, 3644), (-4544, 5363) and (-5115, 6058): the design session's idea (New Crucible row 386), moved a little by Codex (389), in place of one 24 m weir. Every bank then stands at least 2.6 m over the water, and at most 9 m, where the gorge's stand up to 31 m. The riverbed slopes with the water, so a boat has at least 3.2 m under it all the way; with the bed left in steps, two of the rapids would run dry (Codex, 400). The game keeps one level of water to a 100 m square, so a sloped river needs a change to `core/`, which is the Mac's. The game's water has no current.

**True of all three**
- **A road lies in the second channel.** `row_4_1` (z 6350) runs down its north arm for 850 to 920 m. One of them has to move.
- **The hospital can be reached with any one of the twelve road bridges shut**, from the north, east, south and west; the longest way round is 3.8 km more. But with Main shut at the first railroad, downtown reaches it only over bridges (4.5 km instead of 1.9), until Viaduct Street is built (3.5 km, no bridge).
- **Viaduct Street** (z 8750) keeps its signed ramps, 1 in 20 over the first railroad, with the gorge or the held water: the ground there falls no more than 1 in 247, and it meets the highway on the level, 115 m (gorge) or 110 m (held water) before the highway's bridge begins. In the valley its ground falls at 1 in 27 and the highway's bridge begins at the junction.
- **Item 777's railway needs a new profile.** As drawn it is underground nearly all the way. As 777 has its crossings, over `row_4_1` and level across `col_-3_2`, no line keeps 1 in 100 with the gorge or the held water (Codex, New Crucible row 374). What works: the railway goes under the ring, which is already on a bridge 17.7 m up, and over the other six, and the highway dips 1.5 m where it passes under, by (-6450, 7118). The dip comes from keeping the track level for 300 m at Union Station. In the valley no road moves.
- The two parks with schools and the piece of the south strip that lie under the water (New Crucible row 362) are unchanged by this.

**Assumed**: a river's bed is every corner within 15 m of its true edge (for the channel that is the generator's own 75 m); roads climb to a bridge at 1 in 20; boats need item 777's 9 and 6 m, and a deck is 2 m deep; a train needs 7 m under a road's deck and a road 5 m under the railway's.

**Not checked**: none of this was generated or seen in the game, and no boat was tried. A block that is levelled keeps its own flat ground, which softens the valley's slopes and makes steps at its edges. These are the grid's own 100 m banks; `core/earthworks.gd` can shape a bank or a terrace to 2 m, so the real edges can be better than drawn. The held water is drawn ending by z 10300, inside the map (Codex, 392); where it rises there is not designed. The railway's own drawing is `art/map/oxgate_ground_rail.png`.

## Open, for walaby

1. Does draft 6 feel like the place, and a town that size.
4. Oxgate lies about 2.2 km south of the capital's ring: is that near enough to read as its suburb, and does that matter.
2. Where the two railroads go beyond the drawing: which of the map's lines they join.
3. The old site: a university town on the prairie, as walaby suggested, with a name of its own.
