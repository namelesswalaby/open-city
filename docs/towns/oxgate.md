# Oxgate: the town's plan

**Status: started, nothing drawn or signed off.** Written by Claude on the PC from what walaby decided on 2026-12-14. Nothing here is built until he signs this page off, and the map changes only after that, one section at a time.

## Why Oxgate comes before Damhead

walaby, 2026-12-14: "maybe we should start with oxhead ... I am able to reflect on things better there then we can take those design lessons and move forward." Damhead's plan (`docs/towns/damhead.md`) is kept as it stands and picked up again after Oxgate.

## What it is modelled on

Two Midwest cities: **Terre Haute, Indiana**, and **Battle Creek, Michigan** ("its kinda similar to terre huate in many ways"). The research is ChatGPT's: `staging/chatgpt/oxgate_research.md` (how each city got built, era by era, and ten details for Oxgate) and `staging/chatgpt/battle_creek_research.md`. Real places are references for how such a town works; none of their names, buildings or businesses go into the game.

## It moves to the river

walaby, 2026-12-14: "yeah move it to the river". Oxgate's town extent of 2026-12-12 (`tools/map_sections.json`, `town_extents`, `oxgate`: squares [-81, 59, -58, 78], a farming community) has no river and no railway, and a river city without its river is not the place it is modelled on. So the town goes to the river.

**The site, proposed** (to be drawn and agreed before the extents change): the main river's nearest reach to the old site runs north to south about x -1500, z 7300 to 8050, 60 m wide, on empty land outside the ring, about 5.5 km east of the old extent. The town on its **east bank**, as the model city stands on the east bank of a river flowing south. Country roads pass about 1.4 km off on every side (`row_4_1`, `row_5_2`, `col_-1_2`, `col_0_2`). The nearest rail line is about 7.7 km away (the Ditch Line and the Wendwater line): **a railroad has to come to it**, as the railroads made the model city.

**The old site gets a town of its own** (walaby, 2026-12-14: "we gotta put another town where oxgate used to be, maybe it could be like a champaign illinois idk"). Not decided, an idea to plan after Oxgate: a university town on flat prairie, modelled on Champaign-Urbana: a big state university with its quad and its research farms running straight into the corn, a flat street grid, a campus-town strip of cheap food and bars, two towns grown into one. The farmland, sale yard and grocer already on that site would fit it as the edge where the university's farms meet the town. It needs a name of its own.

## The plan, draft 1 (`art/map/plan_oxgate.svg`, `python tools/make_town_plan.py oxgate`)

Laid out as the model city grew, each era where it would have been built, on the east bank of the main river. What the map already gives fits it closely: the mile road `row_5` stops on both banks of the river at z 7950 with no bridge between, which is exactly where the old national road would cross; the north-south mile road at x -50 is where the strip goes; and the interstate passes east of town with an interchange already at that mile road. Numbered as in the drawing:

1. **1816 · The river market**: the first grid on the high east bank, the courthouse square three or four blocks from the water.
2. **1830s · The national road**: the mile road crosses the river on the old bridge (filling today's gap), runs through the market grid as the main street, and bends where it meets the newer grid.
3. **1849 · The canal**, long filled in: its line along the east bank north of the courthouse is now a trail, with a dry dock's site marked.
4. **1850s · The railroad**, a branch from the nearest line, cutting the grid on a diagonal.
5. **The union station** at downtown's north edge and **the rail yards** north-east.
6. **Grain processing** at the north end, from the second model city: silos taller than anything in town, a scale house, the staff gate apart from the trucks'.
7. **The workers' houses**, small and alike, facing the grain elevator's long fence.
8. **1870 · The university**, touching the old grid on its north-east side.
9. **1900s · The second shopping corner**, a ring of small shops where several roads meet, from the streetcar days.
10. **The older neighbourhoods**: porch houses on the grid, lawns, alleys, trees.
11. **Postwar · The strip** on the north-south mile road: two lanes each way and a turn lane, tall signs, a driveway for every business; the mall at its south end.
12. **Postwar subdivisions**, south of downtown and west of the strip.
13. **The interstate's interchange**: gas, motels and fast food at the exit.
14. **The west bank**: bottomland fields and a levee, a small village where the bridge lands.
15. **The old coke works' site**, cleared and fenced, waiting.
16. **The cereal works**, the town's giant (walaby, 2026-12-14: "wheres the big industry tho, battle creek had cereal and terre haute was doing coca cola"): on the river and the rail just north of downtown, long brick mills, a water tower with the company's name, a smokestack seen from everywhere, sidings into every building. On baking days the whole downtown smells of toasted grain: people stopped noticing generations ago.
17. **The glass and bottling works**, after the first model city, where a famous soda bottle was shaped: furnaces and a bottling hall by the river and the rail south of downtown.
18. **The company's offices** on the main street, its free museum and factory tour, its name on the park, the ballfield and the hospital wing.

**Where people live** (draft 2; walaby, 2026-12-14: "this is a good start. but we need some residences"), every era of the town's growth:

19. **The Victorian quarter** south-east of downtown: the old money's big brick and frame houses with turrets and deep porches, brick streets, half of them flats and student rentals now.
20. **The north end**: small bungalows and narrow houses for the mills' and the yards' workers, a corner bar and a church every few blocks.
21. **The east side** beyond the interstate: rows of single-family houses on a plain street grid (walaby, 2026-12-14: "why dont we just make the east side of the interstate rows of single family homes in a grid shape with parks and schools and maybe a hospital closer to the interstate? much of the residental areas of terre haute and battle creek are like this").
25. **Neighbourhood parks**, one in each quarter of the east side: a ballfield, a playground, a shelter house.
26. **Schools**, one beside each park, so no house is far from either.
27. **The hospital**, close to the interstate's exit so ambulances and visitors get in fast, its helipad on the roof, medical offices round it, Beepis's name on one wing.
28. **The main drag off the interstate** (walaby: "like the main drag off of the highway, that would probably be businesses"): the road east from the exit lined with gas stations, fast food, a hotel, car dealers, a bank and a grocery, the houses starting a block behind it on both sides.
22. **Apartment complexes** between the strip and the interstate, by the mall.
23. **The south side**: ranch houses on curving streets, grown out from the first subdivisions.
24. **Farmsteads** on the county roads beyond the town: a house, a barn and a machine shed every half mile, the fields between.

With the older neighbourhoods north of downtown (10), the company houses by the works (7), the postwar subdivisions (12) and the village on the west bank (14), every kind of house the model cities have is placed.

**One company: Beepis** (walaby, 2026-12-14: "lets make them the same company for simplicity, can we call it Beepis"). Beepis makes the cereal and the soda, and bottles it in its own glass: one company owns the town, the grain elevator (6) that feeds its mills, the workers' houses (7) by its fence, the offices on the main street (18), and its name on the park, the ballfield and the hospital wing.

ChatGPT's research details (the missing storefront left as a car park, the grocer between narrow brick shops, the scale house's gravel turn-in, the lodging house over the shops) go into the detail drawings of each district.

## Open, for walaby

1. The site: the east bank at about x -1500, z 7700, or another reach of the river.
2. The railroad: a branch from the nearest line, or a new line through the town.
3. The old site: a university town on the prairie, as walaby suggested, with a name of its own.
