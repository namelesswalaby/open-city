# Oxgate: the town's plan

**Status: the move to the south-west corner agreed; draft 5 (below) is of the old site and is to be redrawn there as draft 6. Not signed off.** Written by Claude on the PC from what walaby decided on 2026-12-14. Nothing here is built until he signs this page off, and the map changes only after that, one section at a time.

## Why Oxgate comes before Damhead

walaby, 2026-12-14: "maybe we should start with oxhead ... I am able to reflect on things better there then we can take those design lessons and move forward." Damhead's plan (`docs/towns/damhead.md`) is kept as it stands and picked up again after Oxgate.

## What it is modelled on

Two Midwest cities: **Terre Haute, Indiana**, and **Battle Creek, Michigan** ("its kinda similar to terre huate in many ways"). The research is ChatGPT's: `staging/chatgpt/oxgate_research.md` (how each city got built, era by era, and ten details for Oxgate) and `staging/chatgpt/battle_creek_research.md`. Real places are references for how such a town works; none of their names, buildings or businesses go into the game.

## It moves to the river

walaby, 2026-12-14: "yeah move it to the river". Oxgate's town extent of 2026-12-12 (`tools/map_sections.json`, `town_extents`, `oxgate`: squares [-81, 59, -58, 78], a farming community) has no river and no railway, and a river city without its river is not the place it is modelled on. So the town goes to the river.

**The site, proposed** (to be drawn and agreed before the extents change): the main river's nearest reach to the old site runs north to south about x -1500, z 7300 to 8050, 60 m wide, on empty land outside the ring, about 5.5 km east of the old extent. The town on its **east bank**, as the model city stands on the east bank of a river flowing south. Country roads pass about 1.4 km off on every side (`row_4_1`, `row_5_2`, `col_-1_2`, `col_0_2`). The nearest rail line is about 7.7 km away (the Ditch Line and the Wendwater line): **a railroad has to come to it**, as the railroads made the model city.

**The old site gets a town of its own** (walaby, 2026-12-14: "we gotta put another town where oxgate used to be, maybe it could be like a champaign illinois idk"). Not decided, an idea to plan after Oxgate: a university town on flat prairie, modelled on Champaign-Urbana: a big state university with its quad and its research farms running straight into the corn, a flat street grid, a campus-town strip of cheap food and bars, two towns grown into one. The farmland, sale yard and grocer already on that site would fit it as the edge where the university's farms meet the town. It needs a name of its own.

## The plan, draft 5 (`art/map/plan_oxgate.svg`, `python tools/make_town_plan.py oxgate`)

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

Numbered as in the drawing:

1. The river, three times as wide as the map has it today (180 m), as wide as the model city's
2. The body of the town: one unbroken grid of single-family houses from the river to the county road and from the north edge to the south, the oldest porch houses nearest downtown, small workers' bungalows to the north, a corner bar and a church every few blocks. Every block not marked otherwise is houses
3. The river flats, south-west: the poorest houses, on the low ground between the first railroad and the levee
4. The east side beyond the interstate, the newer half of town: rows of single-family houses on a plain grid, out to the next mile road
5. Interstate row, the land between the county road and the interstate's reserve: warehouses, a truck stop, self-storage, a lumber yard, a scrapyard; apartment complexes behind the mall
6. 1816 · Downtown: the first street grid on the high east bank, the courthouse on its green; brick blocks of shops with flats above, their doors on the green, and one block in four now a parking lot, kept to the back streets
7. The riverside park, on dry land between the levee and downtown: a continuous walk from the canal trail to the bridge and on south, a bandshell, a boat ramp
8. 1830s · The national road: over the river on the old bridge (the map has a gap there today), through downtown as the main street, a bend, then east to the interstate's exit
9. 1849 · The canal, filled in long ago: its line along the east bank is a trail into the riverside park, a dry dock's site marked
10. **Beepis**, the cereal works: the town's giant on the river and the rail just north of downtown; long brick mills, a water tower with the company's name, a smokestack seen from everywhere. A public street runs through it (36): a church, a car lot, a hydrant, the skyline behind
11. The old mill wing of the Beepis works, dark since the layoffs: broken panes, a faded sign
12. **Beepis**, the glass and bottling works south of downtown, between River Road and the first railroad: furnaces, a bottling hall, a warehouse of empty bottles, sidings, the trucks' gate on the south
13. Beepis's head offices on the main street by the green, its free museum and factory tour
14. 1850s · The first railroad: in from the north beside the interstate, clear of the Road Stop, over the interstate on a bridge, then on a diagonal through the grid and through downtown at street level: a train stops traffic at every red tick
15. The second railroad, east to west over its own river bridge, between the works and downtown, and over the interstate on a bridge; the two lines cross on the flat at the station
16. The union station where the two lines cross, and the rail yards
17. The subway: Mill Street (36) dips under the second railroad here, so no train on it cuts the north side off from downtown
18. The Beepis grain elevator, between the county road and the interstate's reserve: trucks turn in off the county road, stop at a small sampling booth, then the scale, unload under cover and leave by their own way; the staff walk in from the west, clear of the trucks
19. 1870 · The university, touching downtown on its east side: brick halls, short streets, walks under old trees
20. 1900s · The second shopping corner, a ring of small shops where the grid's streets and a diagonal from the station meet, from the streetcar days
21. The Victorian quarter: the old money's big brick and frame houses with turrets and deep porches on brick streets, half of them flats and student rentals now
22. Postwar · The strip, along the national road from the campus toward the interstate: tall signs and uneven forecourts, shared entrances near the ramps; and the mall by the exit
23. The old coke works' site by the tracks, cleared and fenced, waiting
24. The downtown arena, Beepis's name over the door
25. Parks: one in every neighbourhood (a ballfield, a playground, a shelter house), and the big city park on the east side with its pond; none of them across a mile road
26. Schools, one beside each neighbourhood park, a footpath through to each from the streets behind
27. The hospital, by the interstate's exit, its emergency entrance off the cross street on its east side, clear of the shops' queue; medical offices round it, Beepis's name on one wing
28. The main drag east of the interstate: the busiest businesses at the exit and at each mile road (gas, fast food, a hotel, car dealers), quieter stretches between (a bank, a grocery, a corner shop), the houses a block behind
29. The interstate's interchange (on the map already)
30. The west bank: bottomland fields behind a levee, a small village where the bridge lands
31. The old cemetery on the road out of town
32. The county fairgrounds: a grandstand, a dirt track, livestock barns
33. The second college, small and technical, out the national road past the last houses
34. Farmsteads on the county roads beyond the town: a house, a barn and a machine shed every half mile, the fields between
35. River Road and the viaduct: a public street from the bridge down the river side of the glass works to the flats, then east over the first railroad on a viaduct to the county road. With a train stopped across Main, this is the way from the west bank and downtown to the hospital
36. Mill Street: the public street through the Beepis works from the north side to downtown, under the second railroad by the subway (17)
37. Two fire houses, one each side of the first railroad, so no stopped train stands between an engine and a fire
38. Railroad bridges over the interstate, and the viaduct's span over the first railroad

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

**Owed next**: the town's own plan (draft 6) redrawn at the new site with the highway as its strip; and before any building, the map's change, the river's new course and its land heights, a section at a time, with a bridge wherever it crosses a mile road. The draft 5 drawing and its numbered list below are of the old river site.

## How the house grids are built (walaby, 2026-12-14)

"I dont have a problem with some repeating houses because kit homes were and are still a thing", so long as they differ in colour. So a neighbourhood is a few kit-house models repeated (`art/kit_*.py`: bungalow, ranch, foursquare, farmhouse, and more to come), each copy given its own siding and roof colour from a list in a data file, some with a garage or a shed behind; the choice comes from the house's place, so the host and every guest see the same house on the same corner. The game already colours each copy of a repeated model this way for trees and boulders (`core/blocks/dress.gd`); doing it for a house's siding and roof alone is a builder's item, not yet queued. The kit's houses already name their siding, roof and trim apart, and Gemini's pack now holds every house to those names.

## Open, for walaby

1. Does draft 5 feel like the place, and a town that size.
4. Oxgate lies about 2.2 km south of the capital's ring: is that near enough to read as its suburb, and does that matter.
2. Where the two railroads go beyond the drawing: which of the map's lines they join.
3. The old site: a university town on the prairie, as walaby suggested, with a name of its own.
