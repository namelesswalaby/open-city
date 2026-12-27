# Damhead: the town's plan

**Status: LOCKED (2026-12-26).** Layout, Midwest Hamilton County / Geist direction, waterfront, and gameplay role signed off by walaby (2026-12-14 and 2026-12-26). Ready for Wave 2 build.

## 1. Why it exists

**The direction** (walaby, 2026-12-14): the lore below was written before the map became a tribute to the Midwest. "we can keep some of those elements around the reservoir and make it nicer than Geist potentially, but I want that area to reflect hamilton county". So Damhead becomes a wealthy Midwest lake-and-suburb town: lake homes with docks on the reservoir, a marina, roundabouts, a historic courthouse square, farmland turning into subdivisions. Kept from below (walaby, 2026-12-14: "good worldbuilding"): the dam of 1913 and the town it drowned, whose mill chimney shows in a dry summer; and Upper Street, the old part above the water line, as the historic heart, in brick and limestone with its church, the newer money grown round it. **Damhead is the county seat** (walaby, 2026-12-14: "yes"): a courthouse square at its heart, the old shops round it, the county's offices. Dropped: the English parts (the fullers, the board-hut camp, the white-board resort). Original names only.


From the lore (`mods/base/lore/city.json`, `streets.json`):

- **Upper Street** (1795–1830): the old stone village of hill farmers and fullers, named for a small mill dam. The church (1822), a baker, a post office. The churchyard wall runs straight into the lake.
- **Lower Street**: drowned in 1913 when the Works Board's great dam filled the valley. In a dry summer the fulling mill's chimney shows.
- **The Promenade (2020s–2030):** Pure new-money Midwest lakefront. Keep the current stone, glass, and cedar marina, restaurant (Spillway), spa (Headwater Thermal), boutique inn (Weir & Dormer), and real estate office (Vane & Kettle). The 1930s white-board resort lore is **dropped**.
- **The Camp (1908–1913):** **Dropped** from the plan and lore. Keep a clean Hamilton County / Geist footprint; the 1913 dam and the drowned mill chimney in dry summers carry the town's history.

What keeps it alive in 2030: affluent commuters, lake-house owners, and weekenders "forty minutes outside the Collar" buying calm, manicured civic amenities, and lakefront docks, with the old families priced out above the water.

**Decisions locked (2026-12-26):**
- **Waterfront (Q1 -> 1A):** Pure new-money Midwest lakefront (stone/glass/cedar marina, spa, restaurant); 1930s white-board resort dropped.
- **The Camp (Q2 -> 2A):** Dropped completely.

## 2. Its boundary

walaby's approved blue marks of 2026-12-12 are recorded in `tools/map_sections.json` under `town_extents` (commit `3ecc12d5`): Damhead is the union of squares [41, -54, 84, -30] and [75, -81, 99, -31], "wealthy quarter and resort".

Built today: four squares on the map (`mods/base/maps/region.json`, `cells`): `damhead_upper` (78, -53), `damhead_promenade` (75, -60), `damhead_terrace` (75, -61), `damhead_boathouse` (65, -55); the dam (`damhead_outlet`) and the rowing bank are earthworks beside the reservoir. Every player starts here (`spawn`: 7540, -6031).

### The whole area (draft 4: `art/map/plan_damhead_area.svg`, `python tools/make_town_plan.py damhead_area`)

walaby, 2026-12-14: "remember, you have a lot more area to work with than what your drafts are zoomed in on", with his picture of the three districts. Damhead and the Foothills are his town extents of 2026-12-12, exactly as recorded (`tools/map_sections.json`, `town_extents`, `damhead`: squares [75, -81, 99, -31] and [41, -54, 84, -30]); the High estates' oval is read off his picture.

- **Damhead** (squares 75..99, -81..-31: x 7500 to 10000, z -8100 to -3000): the county seat. The city centre on the rail-trail, the marina, neighbourhoods in every mile square, shopping and offices on the mile roads.
- **Foothills** (squares 41..84, -54..-30: x 4100 to 8500, z -5400 to -2900): between the city and the lake, below the dam. Older subdivisions, the golf course and country club, schools and a sports park.
- **High estates** (an oval about 8.4 by 3.8 km round the lake): the hills round the water. Big lots and estates on winding lanes, horse farms, a private club; few through roads.
- **A roundabout at every crossing of the mile roads** across all three.

The detail drawings (roads' widths, junctions, lots, buildings) follow one district at a time, Damhead's centre first.

### What Damhead is designed round (walaby, 2026-12-14, after ChatGPT's five videos)

"The biggest thing I took away is that Carmel essentially built a new downtown without sacrificing its original downtown. I think that's exactly what Damhead needs." His six points, from the videos cited in `staging/chatgpt/street_design.md` and his own reading of them:

1. **Three downtown districts, one walk apart, all on the rail-trail to the marina**: *Upper Street*, the historic courthouse, limestone buildings, independent shops, galleries, the bakery and the church; *Midtown*, converted industrial buildings, breweries, expensive apartments, public art and outdoor dining along the trail; *City Centre*, the performing arts hall, ornamental fountains, underground parking, luxury flats and the municipal offices. "You could experience several generations of development in a single walk."
2. **Roundabouts in pairs round a civic campus**: schools, a library, athletic fields and a landscaped median, a roundabout at each end and a raised crossing between, so every driver meets a roundabout before the busy part.
3. **The farmland still shows**: an original farmhouse among expensive subdivisions, drainage ditches turning into landscaped boulevards, a surviving barn beside a medical office complex, mature tree lines on old property lines, "a cornfield directly across from a luxury shopping centre".
4. **Parallel access roads**: a little street beside the main road for businesses, parking and house entrances, the main road kept for through traffic (as he described for the Omni Mart). To become a road design used throughout Open City.
5. **A suburb with a cultural inferiority complex**: bronze statues of ordinary people doing ordinary things, an absurdly expensive concert hall, immaculate roundabouts with commissioned art, a municipal obsession with architectural consistency, a European-style Christmas market, a plaza with an oversized outdoor screen and lawn seating.
6. **The test of the whole town**: "Can I leave my apartment at 8:30 on a summer evening, walk past a concert on the green, get ice cream, watch people cycling down the trail, and end up overlooking the reservoir at sunset? That's the experience I'd design Damhead around. The wealth should be apparent in how much money the municipality spends making an ordinary Tuesday evening pleasant."

Real places and people are references for how such a town works; none of their names, buildings or likenesses go into the game.

**The five street rules every detail drawing must pass** (ChatGPT's, from the same videos): a roundabout makes a driver turn at its island, with all of Lake Road's five arms kept and the largest vehicle traced; shops face the mile road and share one turn-in, deliveries round the corner; the car street ends but the footpath goes on (a public path from each court to the school, past the pond); front doors on the green, garages from the side, no car park between the green and a shop door; every trail crossing works from both sides, with a place to wait.

### The centre (draft 4: `art/map/plan_damhead_centre.svg`, `python tools/make_town_plan.py damhead_centre`)

Drawn round the 8:30 walk. South to north along the rail-trail: the **City Centre** (the arts hall, a fountain plaza with the outdoor screen and lawn seating, flats over underground parking, the municipal offices), **Upper Street** round the courthouse green and its concert lawn (shops, galleries, the bakery, the ice cream shop, the church), **Midtown** (converted industrial buildings, breweries, apartments, outdoor dining), then the **marina** and the sunset overlook facing west across the water. East of the mile road: the **civic campus** with a roundabout at each end and a raised crossing between, the **lifestyle centre** with its parallel access street and one shared turn-in, the **cornfield** across from it, the **old farmhouse** among the new houses, and a **barn beside the medical offices**.

**The 8:30 walk, as drawn: 1.1 km, about 14 minutes** at walking pace (1.35 m/s): flat in the City Centre, past the concert on the green, ice cream on Upper Street, up the trail through Midtown, to the overlook at sunset. It crosses three roads, each marked with a waiting place.

**Getting to the civic campus** (walaby, 2026-12-14: "there should be more transportation options to the civic campus. the train should go there and so should the walking trail. it doesnt have to be a rail trail"): the **Lake Line** from the city stops twice, at **Damhead Centre** in the City Centre and at **Civic Campus** in the middle of the campus (walaby: "it works better in the middle, then everyone fans out from there. if its on the edge the furhterst side takes the longest to walk to"), its track down the campus's landscaped median road, passing under each roundabout in a shallow cutting so the fields stay whole; a **greenway loop** for walkers and bikes (walaby, 2026-12-14: "why not make the greenway loop back around and connect back to the city center after going thru the medical office complex and thru the shopping center"): from the courthouse green to the campus, on its own path 40 m north of the track (never on it), past the medical offices and the barn, through the shopping centre on its walking street rather than across its car park, across the mile road at a marked crossing into the City Centre plaza, and back up the trail to the green. **2.5 km round: about 31 minutes on foot, 8 by bike.** It crosses the mile road twice (marked crossings) and the Lake Line twice, west of the campus and beside Damhead Centre station: both are to be a bridge or an underpass, never a level crossing.

**Inside the loop** (walaby, 2026-12-14: "maybe like a park in the middle and there's single family homes all around?"): a park in the middle, a lawn, a playground and a pond, about 240 by 180 m, with a street circling it so the houses face the green across it; single-family homes all round it, about 80 on quarter-acre lots; paths from the park out to the greenway on every side, so every house is a short walk from the park, the trail, the school and the shops; a planted buffer between the houses and the track on the west. **Getting in by car** (walaby: "do we have a road connecting it? a park will need parking"): one car entrance, a fourth arm off the campus's east roundabout running south to the street round the park, so no road crosses the track at street level; **parking** in a small lot at the park's east end by the entrance, and parallel parking along the park side of the street round it.

Draft 4 places the centre's parts and traces the walk. Still to draw (draft 5): the streets inside the centre with their widths, each roundabout to the US guide, the blocks' buildings and heights.


**Checked against the design rules** (walaby, 2026-12-14: "lets take a moment and just look it over with our design rules"; then "yes" to the five fixes):

1. **Fire access.** About 80 homes behind one entrance breaks the International Fire Code (Appendix D, D107.1: two separate access roads past 30 homes). Fixed: a 6 m emergency lane, bollarded, from the street round the park to the shopping centre's access street, a path day to day.
2. **The train no longer runs through the City Centre at street level.** It runs in a cutting from the centre's edge to past the campus, covered under every street and the green, open between. No road, path or person crosses it at track level.
3. **The old diagonal road is kept as the Avenue**: a boulevard with shop fronts on both sides from the mile road, its last stretch bent to end at the courthouse green, as the old Midwest capitals ran diagonal avenues into their centres.
4. **The downtown station moved to the middle**: Upper Street station, under the green, its entrance on the green with lifts and stairs. Upper Street is 80 m from it, the City Centre 280 m, Midtown 350 m (was about 700), the marina 830 m (was over 1 km).
5. **The trail and greenway cross the train on flat bridges**, because the track is in a cutting: no ramps to climb, so the crossings meet the Access Board's slopes as a matter of course.

Still open from that review: One Note Different in the drawing itself (the statues, the beige rules, the Christmas market; and the old courthouse, now that the Stewardship's Ledger judges, kept as a wedding venue and museum that still flies the county flag); the What If rule (where bollards stop cars, a car meeting a train in the cutting); and keeping building counts sensible this near the spawn, where the host is already slow.
## 3. How you arrive

- **Lake Road** (1802) from the city, north-east. Its arrival at Damhead (five arms at 7950, -4850) fails the section check's R2; walaby chose a roundabout of the US guide's size, plan only (2026-12-14).
- The town's own streets: `lake_town_street_ew`, `lake_town_street_ns`, `lake_town_link`, `damhead_terrace`, `damhead_service` (the dam road).
- **The train:** none today. The Lake Line is to loop through the station inside the Branches, at the dam; its route and stops are still open (`NOW.md`, item 544).

**Q3 (locked):** Yes — the Lake Line runs in a covered/open cutting (zero level crossings) with two stations: **Upper Street** (underground, entrance on the courthouse green with stairs and elevators) and **Civic Campus** (centered in the campus median).

## 4. Streets and blocks

Each building has a sheet in `staging/gemini/` (who works there, who lives there, three things to use, its sign):

| Block | Buildings |
|---|---|
| `damhead_upper` | bakery (Orme's Bakehouse) |
| `damhead_promenade` | boutique inn (the Weir & Dormer), terrace restaurant (Spillway), spa (Headwater Thermal), estate agent (Vane & Kettle) |
| `damhead_terrace` | penthouse flats (Watermark Court), hillside duplex, terraced villa, glass courtyard home |
| `damhead_boathouse` | the boathouse |
| the dam | outlet, gauge house, turbine hall |

**Q4 (locked):** Yes — Upper Street is the brick-and-limestone historic core around the courthouse green, keeping the bakery (Orme's Bakehouse), church, post office, independent shops, galleries, and ice cream shop.

**The drawing: `art/map/plan_damhead.svg`, draft 3** (`python tools/make_town_plan.py damhead`; what stands today is read from the map, the proposal is written in that tool). Draft 1 laid Damhead out as an old county-seat town ("doesnt look much like carmel or geist or fishers to me"); draft 2 put suburbs round the old round reservoir ("am I missing something? this looks the same as before"). Draft 3 redraws the reservoir itself, walaby: "yeah go ahead":

1. **The reservoir as a long, winding valley lake**, a dammed creek with fingers up its side valleys; the dam stays where it is. Today's square-edged water is the dotted outline. This is the biggest change: the map must draw water as a shape, not 100 m squares, before the town can be built round it.
2. Lake lots all along the shore, every finger and cove: private docks and boat lifts.
3. A roundabout at every crossing of the mile roads, and where Lake Road arrives.
4. City centre: mid-rise shops and flats on short blocks round a plaza and green, a performing arts hall, parking garages; the old courthouse kept on its green as the county's seat.
5. Rail-trail through the centre on the old car line's bed, from the farmland to the marina.
6. Marina, lakeside restaurant and the one public beach (where players start).
7. Neighbourhoods filling the mile square: each with one entrance off the mile road, a loop street, cul-de-sacs and a retention pond.
8. A lifestyle shopping centre and strip malls on the mile road, by the roundabout.
9. An office park beside the arterial.
10. A golf course and country club below the dam.
11. A megachurch and its car park on the mile road.

Draft 3 is placement only: sizes of each building, the streets' widths and the junctions are drawn in draft 2, once walaby has said yes or no to where each thing goes.

## 5. Its people

From the sheets: 21 residents in the terrace homes and about 20 working jobs (bakers, inn staff, chef and waiters, spa attendants, estate agent and surveyor, boatmen, water engineers, a dam watchman, a concierge). None of it is in the game yet: the rows are in the sheets, waiting to be landed one building at a time.

## 6. What a player does there

From the sheets, three usable things in each building (crates, benches, armchairs, a service bell, loungers, the contour model, the skiff at the landing). The big draws: the dam crest and its 34 m face, the reservoir and the boathouse landing, the bell-mouth overflow.

**Gameplay role (Q5 -> 3C, locked 2026-12-26):** Both — a calm, pleasant scenic starting town and home base in normal/Sandbox play (the 8:30 Tuesday evening walk, marina/boating, rail-trail, low-friction onboarding before heading into the city), **and** a high-value wealth contrast in No Bull Mode (high-end cars, lakefront estates, and prickly municipal scrutiny / faster police and Social Credit pushback if the player stirs up trouble).

## 7. What's checked when it's built

- The map checks over Damhead's section (`tools/check_section.py`), once Damhead has a section in `tools/map_sections.json` (it has none today).
- `check_earth` for the dam and the rowing bank (the bank's staff ramp is 1 in 4.3 today: item 506).
- The roundabout to the US guide, its largest vehicle traced (`CONTRIBUTING.md`).
- Pictures of the town by day and by night, judged by walaby on the PC.

## 8. Draft Terrain-Wrapped Road Proposal (2026-12-26 — Pending Review)

*Note: Not yet signed off. Added for independent agent/owner review against live `mods/base/maps/region.json` heights and `tools/make_region.py`.*

- **Live terrain facts (`region.json` `heights`):** Mountain peaks at **327 m** at `(7000, -7200)` with a 150–327 m massif (`x = 5200..7600, z = -7600..-6800`) dropping 250+ m into the 18 m north reservoir shore (`>14%` cliff zones where straight mile roads must stop).
- **Existing built constraint — The Branches (`make_region.py` lines 389–410):** Occupies `i = 61..69, j = -53..-48` (`x = 6050..6950, z = -5350..-4750`, including `w1..w4`, `e1..e4`, `branches_north`, `branches_south`, and `branches_ramp_flank` at `[68, -53]`), plus `damhead_boathouse` at `[65, -55]`. Do not route `row_-3_1` (`z = -4750`) across the gorge through `w4`/`e4`.
- **Proposed 5 terrain-wrapped corridors (all targeting ≤8–9% / 1-in-11 max grade):**
  1. **North Mountain Beltway:** Follows the 85–95 m northern shelf (`z ≈ -8000..-7850`, `<2%` grade) from `col_3_1` `(4750, -7950)` around the NE shoulder `(8350, -7050)` onto Damhead's flat 85–95 m east plateau.
  2. **West Flank Parkway:** Follows the 60–85 m west slope (`x ≈ 4750..5200, z = -4750..-7950`, `<3%` grade) from Foothills to the North Beltway to close a 360° mountain/lake loop.
  3. **Summit Switchback Drive:** Climbs off the NW saddle `(5200, -7980)` via broad switchbacks (`95 m → 290 m`, `≤8%` grade) to High Estates cliffside lots and a summit private club/overlook.
  4. **South Gorge Bypass (`z = -4450`):** Swings south of The Branches (`w4`/`e4` stop at `-4750`) with a dedicated north spur to `branches_south` (`[65, -49]`) and ties `branches_lake_ramp` (`[68, -53]`) east to Damhead's plateau (supplementing Lake Road's 1-in-11 east climb).
  5. **Cove & Marina Cul-de-Sacs:** Short downhill spurs off the east plateau and west flank to lake docks, keeping through-traffic off the steep bluffs.
