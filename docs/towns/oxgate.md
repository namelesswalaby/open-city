# Oxgate: the town's plan

**Status: draft 4 drawn, not signed off.** Written by Claude on the PC from what walaby decided on 2026-12-14. Nothing here is built until he signs this page off, and the map changes only after that, one section at a time.

## Why Oxgate comes before Damhead

walaby, 2026-12-14: "maybe we should start with oxhead ... I am able to reflect on things better there then we can take those design lessons and move forward." Damhead's plan (`docs/towns/damhead.md`) is kept as it stands and picked up again after Oxgate.

## What it is modelled on

Two Midwest cities: **Terre Haute, Indiana**, and **Battle Creek, Michigan** ("its kinda similar to terre huate in many ways"). The research is ChatGPT's: `staging/chatgpt/oxgate_research.md` (how each city got built, era by era, and ten details for Oxgate) and `staging/chatgpt/battle_creek_research.md`. Real places are references for how such a town works; none of their names, buildings or businesses go into the game.

## It moves to the river

walaby, 2026-12-14: "yeah move it to the river". Oxgate's town extent of 2026-12-12 (`tools/map_sections.json`, `town_extents`, `oxgate`: squares [-81, 59, -58, 78], a farming community) has no river and no railway, and a river city without its river is not the place it is modelled on. So the town goes to the river.

**The site, proposed** (to be drawn and agreed before the extents change): the main river's nearest reach to the old site runs north to south about x -1500, z 7300 to 8050, 60 m wide, on empty land outside the ring, about 5.5 km east of the old extent. The town on its **east bank**, as the model city stands on the east bank of a river flowing south. Country roads pass about 1.4 km off on every side (`row_4_1`, `row_5_2`, `col_-1_2`, `col_0_2`). The nearest rail line is about 7.7 km away (the Ditch Line and the Wendwater line): **a railroad has to come to it**, as the railroads made the model city.

**The old site gets a town of its own** (walaby, 2026-12-14: "we gotta put another town where oxgate used to be, maybe it could be like a champaign illinois idk"). Not decided, an idea to plan after Oxgate: a university town on flat prairie, modelled on Champaign-Urbana: a big state university with its quad and its research farms running straight into the corn, a flat street grid, a campus-town strip of cheap food and bars, two towns grown into one. The farmland, sale yard and grocer already on that site would fit it as the edge where the university's farms meet the town. It needs a name of its own.

## The plan, draft 4 (`art/map/plan_oxgate.svg`, `python tools/make_town_plan.py oxgate`)

Drafts 1 and 2 laid the eras out but did not feel like either model city (walaby, 2026-12-14: "does this feel representative of a town the size of battle creek or terre haute?"). What draft 3 changes: the river is **Wabash-wide** (his word: "wabash wide"; 180 m where the map has 60); the body of the town, grids of single-family houses, fills the land between the river and the interstate, with his east side beyond it as the newer half; the strip runs along the national road out to the interstate's exit, the mall there; there are **two railroads** crossing on the flat at the station, at street level through town, with one underpass so a stopped train never cuts a neighbourhood off (ChatGPT's Decatur study, `staging/chatgpt/decatur_research.md`); the grain elevator sits between the county road and the interstate with its own truck loop (the same study caught draft 2's elevator drawn across the road); the everyday landmarks are placed; and the town shows its losses: a dark wing of the Beepis works, the coke works' cleared site, a downtown where one block in four is a parking lot. A small airport lies further east, off the drawing.

**Draft 4** (walaby, 2026-12-14, of draft 3: "starting to feel more like it, but the space is still empty. does it feel like a town that size yet? I dont think so"): no blank land inside the town. One unbroken grid of houses is the base, from the river to the county road and from z 5650 to 9950, and every block not marked otherwise is houses; the strip between the county road and the interstate is warehouses, a truck stop and yards; the east side runs out to the next mile road. The built area is now about 4.7 by 4.3 km (5.8 km with the west bank), roughly half the model cities' width.

The map fits the model: the mile road stops on both banks of the river with no bridge between, where the national road would cross; and the interstate has an interchange on that road already.

Numbered as in the drawing:

1. The river, three times as wide as the map has it today (180 m), as wide as the model city's
2. The body of the town: one unbroken grid of single-family houses from the river to the county road and from the north edge to the south, the oldest porch houses nearest downtown, small workers' bungalows to the north, a corner bar and a church every few blocks. Every block not marked otherwise is houses
3. The river flats, south-west: the poorest houses, between the tracks and the levee
4. The east side beyond the interstate, the newer half of town: rows of single-family houses on a plain grid, out to the next mile road
5. Interstate row, the strip of land between the county road and the interstate: warehouses, a truck stop, self-storage, a lumber yard, a scrapyard; apartment complexes behind the mall
6. 1816 · Downtown: the first street grid on the high east bank, the courthouse on its green; brick blocks of shops with flats above, and one block in four now a parking lot
7. The riverside park between downtown and the water: a levee walk, a bandshell, a boat ramp
8. 1830s · The national road: over the river on the old bridge (the map has a gap there today), through downtown as the main street, a bend, then east to the interstate's exit
9. 1849 · The canal, filled in long ago: its line along the east bank is a trail, a dry dock's site marked
10. **Beepis**, the cereal works: the town's giant on the river and the rail just north of downtown; long brick mills, a water tower with the company's name, a smokestack seen from everywhere. An ordinary street runs in front of it: a church, a car lot, a hydrant, the skyline behind
11. The old mill wing of the Beepis works, dark since the layoffs: broken panes, a faded sign
12. **Beepis**, the glass and bottling works south of downtown: furnaces, a bottling hall, a warehouse of empty bottles, sidings off the railroad
13. Beepis's head offices on the main street by the green, its free museum and factory tour
14. 1850s · The first railroad, cutting the grid on a diagonal and running through downtown at street level: trains stop traffic at every red tick
15. The second railroad, east to west over its own river bridge, between the works and downtown; the two lines cross on the flat at the station
16. The union station where the two lines cross, and the rail yards
17. The subway: the one street that dips under the tracks, so a stopped train never cuts the north side off from downtown
18. The Beepis grain elevator, between the county road and the interstate: trucks stop at a small sampling booth, then the scale, unload under cover and leave by their own way; the staff walk in from the west, clear of the trucks
19. 1870 · The university, touching downtown on its east side: brick halls, short streets, walks under old trees
20. 1900s · The second shopping corner, a ring of small shops where several streets meet, from the streetcar days
21. The Victorian quarter: the old money's big brick and frame houses with turrets and deep porches on brick streets, half of them flats and student rentals now
22. Postwar · The strip, along the national road from the campus out to the interstate: tall signs, a driveway for every business, apartments behind; and the mall by the exit
23. The old coke works' site by the tracks, cleared and fenced, waiting
24. The downtown arena, Beepis's name over the door
25. Parks: one in every neighbourhood (a ballfield, a playground, a shelter house), and the big city park on the east side with its pond
26. Schools, one beside each neighbourhood park
27. The hospital, by the interstate's exit so ambulances and visitors get in fast, medical offices round it, Beepis's name on one wing
28. The main drag east of the interstate: gas stations, fast food, a hotel, car dealers, a bank, a grocery; the houses start a block behind it
29. The interstate's interchange (on the map already)
30. The west bank: bottomland fields behind a levee, a small village where the bridge lands
31. The old cemetery on the road out of town
32. The county fairgrounds: a grandstand, a dirt track, livestock barns
33. The second college, small and technical, out the national road past the last houses
34. Farmsteads on the county roads beyond the town: a house, a barn and a machine shed every half mile, the fields between

**One company: Beepis** (walaby, 2026-12-14: "lets make them the same company for simplicity", then "lets call it beepis because thats funnier"). Beepis makes the cereal and the soda and bottles it in its own glass, and its name is on the arena, a hospital wing and the park.

## How the house grids are built (walaby, 2026-12-14)

"I dont have a problem with some repeating houses because kit homes were and are still a thing", so long as they differ in colour. So a neighbourhood is a few kit-house models repeated (`art/kit_*.py`: bungalow, ranch, foursquare, farmhouse, and more to come), each copy given its own siding and roof colour from a list in a data file, some with a garage or a shed behind; the choice comes from the house's place, so the host and every guest see the same house on the same corner. The game already colours each copy of a repeated model this way for trees and boulders (`core/blocks/dress.gd`); doing it for a house's siding and roof alone is a builder's item, not yet queued. The kit's houses already name their siding, roof and trim apart, and Gemini's pack now holds every house to those names.

## Open, for walaby

1. Does draft 4 feel like the place, and a town that size.
2. Where the two railroads go beyond the drawing: which of the map's lines they join.
3. The old site: a university town on the prairie, as walaby suggested, with a name of its own.
