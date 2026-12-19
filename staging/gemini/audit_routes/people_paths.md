# People Paths, Walking Network, Trails & Bike/Greenway Audit (`people_paths.md`)

*Zero-sampling audit of every route walked by players or NPCs on `base:region` at commit `7f0d9e065`: `core/walk_net.gd`, `mods/base/people/footways.json`, `errands.json`, `road_sense.json`, `tools/branches_walks.py` (22 resident loops), Damhead Promenade & Rowing Switchback, North Arrivals 420 m footpath, 3 Wend Ferry walks, city/town sidewalks & curb interfaces, desire lines, and bicycle/greenway facilities.*

## 1. Verbatim Engine Check Results (`base:region` at `7f0d9e065`)

### `walknet_region` (`godot --headless -- --host --walknet --map=base:region`)
```text
WALKNET built in 7453 ms, again in 240 ms
WALKNET 1403 loops, 33214 points, 5277 crossings, 8 groups (7701 ms)
WALKNET group of 321 blocks, 12891 points, about (-246, -1516), square (-2, -15): base:bungalows, base:estate, base:houses, base:park
WALKNET group of 281 blocks, 11388 points, about (1182, -1575), square (12, -16): base:bungalows, base:estate, base:warehouses, base:houses
WALKNET group of 110 blocks, 4220 points, about (-1836, -528), square (-18, -5): base:terrace, base:houses, base:warehouses, base:shops
WALKNET group of 46 blocks, 1927 points, about (-221, 699), square (-2, 7): base:park, base:terrace, base:houses, base:shops
WALKNET group of 53 blocks, 1696 points, about (-6255, 8008), square (-63, 80): base:oxgate_strip_1w, base:oxgate_strip_1e, base:oxgate_strip_2w, base:oxgate_strip_2e
WALKNET group of 24 blocks, 768 points, about (-7950, 9350), square (-80, 94): base:oxgate_flats_kiln_1, base:oxgate_flats_kiln_0, base:oxgate_flats_viaduct_0, base:oxgate_flats_viaduct_1
WALKNET group of 12 blocks, 288 points, about (7150, 5450), square (72, 54): base:stone_row, base:stanehollow_pub, base:stanehollow_chapel, base:stanehollow_shops
WALKNET group of 2 blocks, 36 points, about (7542, -6050), square (75, -61): base:damhead_terrace, base:damhead_promenade SMALL (nearest other 6549.3 m, (7541, -5966) to (1841, -2741); motorway true, lanes true)
WALKNET biggest group 321 blocks; 1 small groups
WALKNET: FAIL
```

### `kerbs` & `pavewalk` (Headless Godot)
```text
KERBS ok: the square (14, -16)'s kerbs are edges to grind: 2 runs, the longest 103.9 m (10 or more)
KERBS ok: a stretch of kerb with clear pavement behind it to drive at: (1428.826, 9.470032, -1600.0), the right side
KERBS ok: a car at 20 m/s, 30 degrees to the kerb, rides up and over onto the pavement: its middle over the middle of the pavement true, standing 0.43 m higher than on the road (a 0.15 m kerb; 0.09 wanted), 79% of its speed kept (60% wanted)
KERBS ok: a car at 10 m/s, 45 degrees to the kerb, gets over it onto the pavement (item 80): its middle over the middle of the pavement true, standing 0.16 m higher than on the road (0.09 wanted), 80% of its speed kept
KERBS ok: a car at 5 m/s, 8 degrees to the kerb, is turned away by it: it ends -0.1 degrees towards the kerb (1 or less wanted: along it or away), its middle 3.20 m from the road's middle at most (the pavement begins at 4.30), 19.0 m driven
KERBS ok: the map's kerb costs nothing at town speeds (item 228): 0 harm at 10 m/s, 0 at 5 m/s (0 at 20 m/s, not judged)
KERBS road height at the spot 9.47
KERBS: PASS
PAVEWALK rules: pedestrians 60; footways on the flags true
PAVEWALK place base:stone_row at [71.0, 53.0] at (7100, 5300): 1068.7 walker-seconds on a way, 1004.4 on its pavement; 30 walkers now; the square's loops 2, 1 of them on a pavement
PAVEWALK place base:quarry_crusher at [74.0, 53.0] at (7400, 5300): 0.0 walker-seconds on a way, 0.0 on its pavement; 0 walkers now; the square's loops 0, 0 of them on a pavement
PAVEWALK place base:stone_farm at [70.0, 55.0] at (7000, 5500): 783.9 walker-seconds on a way, 714.2 on its pavement; 30 walkers now; the square's loops 2, 1 of them on a pavement
PAVEWALK place base:stanehollow_shops at [72.0, 55.0] at (7200, 5500): 794.4 walker-seconds on a way, 717.3 on its pavement; 30 walkers now; the square's loops 4, 2 of them on a pavement
PAVEWALK pavement: ok: 2647.0 walker-seconds on a way's ground, 92.0% of them on its pavement (at least 80%); by part: { "pavement": 2436.0, "off": 2754.6, "shoulder": 108.0, "road": 103.0 }
PAVEWALK: PASS
```

## 2. Summary of Findings

| ID | Route / System | `(x, z)` | Severity | Certainty | Core Defect (Game vs Required) |
|---|---|---|---|---|---|
| `people_paths-01` | Whole-map `walk_net.gd` graph | Map-wide (8 islands) | `blocks` | `measured` | **`WALKNET: FAIL`** — 1,403 loops split into **8 disconnected pedestrian islands**; motorways sever City Centre from East Side & South Side; Oxgate Flats severed from Oxgate Strip; Damhead isolated 6,549 m; **204 of 1,053 placed squares** absent from walknet |
| `people_paths-02` | All street & avenue sidewalks/curbs | Map-wide | `blocks` | `measured` | **0 curb ramps** and **0 detectable warning surfaces (DWS)** anywhere in `ways_look.json` or `core/ways.gd`; pedestrians face vertical 0.15 m, 0.18 m (Plat), and **0.22 m (Oxgate)** step barriers (`PROWAG §§R304, R305`) |
| `people_paths-03` | `damhead_rowing_bank` switchback (`rowing_switchback()`) | `(6520, -5474..-5455)` | `wrong` | `measured` | 66.5 m × 3.0 m switchback reaches **8.3% (`1:12`)** grade with 3.45 m vertical rise; check intermediate level rest landings (`PROWAG §R407`: level 1.52 m landing required every 0.76 m vertical rise) and handrails (`R409`) |
| `people_paths-04` | `mods/base/ways/north_station.gd` walks & 420 m path | `(793..957, -10271..-9655)` | `wrong` | `measured` | 2.0 m stone ribbon path (`420 m` long) to The Plat is **too narrow for two-way shared use** (3.0–3.6 m FHWA min), lacks lighting & DWS at its `2.68 m` crosswalk (`x=806, z=317` local), and sits outside `walk_net.gd` |
| `people_paths-05` | `tools/branches_walks.py` (22 resident loops) | `(6200..6500, -5600..-5200)` | `minor` | `measured` | All 22 Branches walks are hardcoded local loops (`branches_resident.gd`) disconnected from city `walk_net.gd` (`pavement_ring=false` on all 10 Branches blocks) |
| `people_paths-06` | Bike lanes, bike paths & greenways | Map-wide | `wrong` | `measured` | **0.0 km of bike lanes, bike paths, shared-use paths, or greenways exist anywhere in-game** despite Midwest reference towns (Carmel Monon Trail, Battle Creek Linear Park) and `docs/towns/damhead.md` & `oxgate.md` plans |
| `people_paths-07` | `mods/base/ways/ways_look.json` crossings & `give_way` | Map-wide | `wrong` | `measured` | Crosswalks use 0.70 m stripes (above MUTCD 3C.03 max 0.61 m / 24 in), 1.0 m stop-bar setback (below 1.22 m / 4 ft MUTCD §3B.19 min), and UK-style broken `give_way` dashes instead of US triangular yield lines |
| `people_paths-08` | Unpaved / informal desire lines ("elephant paths") & forest cuts | Edge forests & rural squares | `minor` | `measured` | `edge_forest.gd` and `west_forest.gd` clear 11–16 m corridors only along mapped roads/rivers/lines — **0 carved forest footpaths or desire-line trails** exist; Stanehollow relies on virtual `footways.json` roadside edges without physical sidewalks |

## 3. Detailed Findings

### `people_paths-01` — City & Region Walking Network (`walk_net.gd`)
- **Place**: Map-wide (`(-246,-1516)`, `(1182,-1575)`, `(-1836,-528)`, `(-221,699)`, `(-6255,8008)`, `(-7950,9350)`, `(7150,5450)`, `(7542,-6050)`) | **Kind**: Whole-map pedestrian graph | **Source**: `core/walk_net.gd:37-164`, `mods/base/people/errands.json`, `tools/walk_net.gd` (`WALKNET: FAIL`)
- **What is wrong**: `walknet_region` measures **1,403 loops, 33,214 points, 5,277 crossings, and 8 disconnected islands** (`WALKNET: FAIL`, 1 small group: Damhead 2 blocks isolated 6,549.3 m). Crucially, `north_south` and `east_west` motorways sever the city into **4 isolated walking islands** (Group 1 Centre/North 321 blks, Group 2 East/NE 281 blks, Group 3 West 110 blks, Group 4 South 46 blks) because `east_bridge` and `south_bridge` sidewalks do not bridge `walk_net`'s `26 m` join threshold across motorway decks! Furthermore, Oxgate Strip (53 blks) is severed from Oxgate Flats (24 blks), and **204 of 1,053 placed squares** have zero `walk_net` loops.
- **Reference**: US Access Board PROWAG 36 CFR Part 1190 §R302.1 (continuous accessible pedestrian circulation network across bridges and overpasses); FHWA Pedestrian Safety Guide.
- **Real Midwest examples**: 1) Carmel Keystone Pkwy bridge crossings (106th, 116th, 126th, 136th St — continuous sidewalks + multi-use paths over expressway; OSM/IndianaMap); 2) Terre Haute US 41 / Wabash Ave continuous city sidewalk grid (IndianaMap); 3) Battle Creek W Michigan Ave & Kalamazoo River bridge walks (NAIP).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Generator & runtime fix in `core/city.gd` (`_foot_loops`) and `core/walk_net.gd`: include every kerbed bridge/avenue sidewalk (`east_bridge`, `south_bridge`, `avenue_*`) as explicit walkable loops in `_foot_loops` so pedestrians can cross over motorways and rivers on bridge decks, and add `paths.pavement` loops to Damhead Upper, Damhead Boathouse, The Branches, and Oxgate connector roads.

### `people_paths-02` — Sidewalk curbs & crosswalk transitions
- **Place**: Map-wide (every kerbed avenue, street, and junction) | **Kind**: Curbs, curb ramps & detectable warnings | **Source**: `mods/base/ways/ways_look.json:56,86,119,181,217,254,290,328,377,413,449,487,524`, `core/ways.gd`
- **What is wrong**: **0 curb ramps** and **0 detectable warning surfaces (DWS)** exist anywhere in the game's road/street system. Every sidewalk meets crosswalks at an abrupt vertical curb step of **0.15 m** (avenues/streets), **0.18 m** (The Plat), or **0.22 m (8.7 in — Oxgate `market_street`)**. Required: perpendicular or parallel curb ramps ≤ **8.33% (1:12)** slope, **1.22 m (48 in)** min clear width, **≤ 2.0%** cross slope, and **0.61 m (24 in)** contrasting truncated-dome DWS at every crossing.
- **Reference**: US Access Board PROWAG 36 CFR Part 1190 §§R302.2, R302.5, R304, R305 (https://www.access-board.gov/prowag/technical.html).
- **Real Midwest examples**: 1) Carmel Main St & Rangeline Rd intersections (39.978, -86.128; OSM/IndianaMap: dual perpendicular curb ramps + yellow DWS at every corner); 2) Battle Creek W Michigan Ave downtown (42.321, -85.180; NAIP/Mapillary); 3) Terre Haute Wabash Ave downtown (39.467, -87.410; IndianaMap).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Generator/engine fix in `core/ways.gd` & `core/junctions.gd`: at every drawn crosswalk mouth (`crossings != null`), depress the kerb mesh over a 1.5 m ramp run (slope ≤ 8.3%) to flush road elevation and paint a 0.61 m contrasting yellow DWS strip per Unit 7 and Unit 9; cap `market_street` kerb height at 0.15 m (6 in).

### `people_paths-03` — `damhead_rowing_bank` switchback ramp (`rowing_switchback()`)
- **Place**: (6520, -5474) to (6520, -5455) — Country North-East (Damhead) | **Kind**: Pedestrian bank switchback ramp | **Source**: `tools/make_region.py:212`, `mods/base/maps/region.json` (`earthworks[4].ramps[0]`)
- **What is wrong**: Earthworks ramp is `3.0 m` wide, `66.5 m` long across `14` vertices, rising `3.45 m` (`30.55 m` to `34.00 m`) with max segment grade **`8.33%` (`1:12`)**. While `8.3%` meets ADA/PROWAG ramp slope limit (`1:12`), a pedestrian ramp rising `3.45 m` at `8.3%` requires **level rest landings (`≥ 1.52 m` long, ≤ 2% slope) every `0.76 m` (30 in) of vertical rise** (at least 4 landings) plus **continuous bilateral handrails (`0.86–0.96 m` high)** and edge protection, none of which exist on the bare graded earthworks ramp.
- **Reference**: US Access Board PROWAG 36 CFR Part 1190 §§R407.6 (30 in max rise per run), R407.7 (landings), R409 (handrails).
- **Real Midwest examples**: 1) White River State Park bank switchback ramps, Indianapolis IN (39.767, -86.170; IndianaMap: level landings + steel handrails); 2) Geist Reservoir / Eagle Creek accessible boat-launch walks, IN (39.865, -86.305; IndianaMap); 3) Battle Creek Linear Park embankment ramps (42.322, -85.182; NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Verify/insert 4 level `2.0 m` rest landings in `tools/make_region.py` `rowing_switchback()` and add bilateral 0.90 m handrails and edge curbs along the switchback.

### `people_paths-04` — North Arrivals `walk` & `path` (420 m stone ribbon to The Plat) + crosswalk
- **Place**: (793..957, -10271..-9655) — Country North-East (North Arrivals) | **Kind**: Custom scripted terminal footpath & crossing | **Source**: `mods/base/ways/north_station.gd:394-408`
- **What is wrong**: 1) Both `walk` and the `420 m` connector `path` are **`2.0 m` (`6.6 ft`) wide** — adequate for a sidewalk (PROWAG ≥ 1.52 m) but **1.0–1.6 m too narrow** for a two-way shared-use path (`3.05–3.66 m` FHWA min) and completely unlit along the 420 m forest stretch (`z = 375..795` local). 2) Crosswalk at `x=806, z=317` local is `2.68 m` wide with `0.41 m` bars, has a `0.43 m` stop bar, and custom `STOP`/`YIELD` signs, but lacks curb ramps, 0.61 m DWS domes, and W11-2 pedestrian warning signs. 3) None of North Arrivals' walks are registered in `core/walk_net.gd`.
- **Reference**: FHWA Bikeway Selection Guide (10–12 ft shared-use path); MUTCD 11th Ed. §§3C.02, 2C.54; PROWAG §§R304, R305.
- **Real Midwest examples**: 1) Monon Greenway, Carmel IN (39.978, -86.129; OSM/IndianaMap: 10–14 ft paved path with bollards/lighting/W11-15 crossings); 2) Indianapolis Cultural Trail (39.768, -86.158; IndianaMap); 3) Battle Creek Linear Park Trail (42.321, -85.180; NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `mods/base/ways/north_station.gd:_roads()`: widen the 420 m `path` from `2.0 m` to `3.0–3.6 m` (Unit 11), add 0.61 m DWS pads & W11-2 sign at the `z=317` crosswalk, and register the terminal walk loop with `walk_net`.

### `people_paths-05` — 22 scripted resident loops (`W1..W4`, `E1..E4`, `north`, `south`)
- **Place**: (6200..6500, -5600..-5200) — Country North-East (The Branches) | **Kind**: Scripted NPC walking paths | **Source**: `tools/branches_walks.py:3-109`, `tools/make_branches.py:65,83`
- **What is wrong**: All 22 resident walks (residents 1–20 + stewards 21–22) run on isolated `branches_resident.gd` waypoint loops on the elevated `y=49.59 m` and `y=25.4 m` decks (`pavement_ring=false` on all 10 blocks), with zero connection to city `walk_net.gd` pedestrians.
- **Reference**: PROWAG §R302.1; `core/walk_net.gd`.
- **Real Midwest examples**: 1) Carmel City Center pedestrian plaza & upper decks (39.970, -86.127; IndianaMap: continuous public integration); 2) Indianapolis Circle Centre skywalks/street links (39.766, -86.159; IndianaMap); 3) Terre Haute ISU campus pedestrian mall (39.471, -87.408; IndianaMap).
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Export ground-level & `LakeWalk` `paths.pavement` loops in `tools/make_branches.py` so `walk_net.gd` links Damhead and The Branches.

### `people_paths-06` — Bicycle lanes, shared-use paths & greenways
- **Place**: Map-wide (`0.0 km` built) | **Kind**: Bicycle & micromobility network | **Source**: Repo-wide scan (`mods/base/**/*.json`, `*.tscn`); `docs/towns/damhead.md`, `docs/towns/oxgate.md`
- **What is wrong**: **0 bike lanes, 0 bike paths, 0 shared-use paths, and 0 greenways** exist anywhere in `base:region` (all 7 `cycle` string matches in `mods/base/` refer to motorcycles/weather/camera). Real Midwest peer cities (Carmel's Monon Greenway & 200+ miles of multi-use paths, Terre Haute Heritage Trail, Battle Creek Linear Park) feature dense bikeway & trail networks, and both `docs/towns/damhead.md` (2.5 km greenway loop) and `docs/towns/oxgate.md` (canal trail) explicitly require them.
- **Reference**: MUTCD 11th Ed. Part 9 (§§9B, 9E — https://mutcd.fhwa.dot.gov/); FHWA Bikeway Selection Guide (10–12 ft / 3.0–3.6 m shared-use path, 5–6 ft / 1.5–1.8 m bike lane — https://safety.fhwa.dot.gov/ped_bike/tools_solve/docs/fhwasa18077.pdf).
- **Real Midwest examples**: 1) Monon Greenway, Carmel IN (39.978, -86.129; OSM/IndianaMap: 10–14 ft paved rail-trail with marked crossings); 2) Terre Haute National Road Heritage Trail (39.467, -87.385; IndianaMap: 10 ft paved greenway); 3) Battle Creek Linear Park Trail, MI (42.321, -85.180; OSM/NAIP: 10 ft paved multi-use trail).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Add a `shared_use_path` look (`3.6 m` paved asphalt, yellow dashed center, green Unit 11 crossings) and `bike_lane` option (`1.5–1.8 m` + `0.6 m` buffer) to `mods/base/ways/ways_look.json` and `core/ways.gd`, then build the Damhead Rail-Trail/Greenway Loop, Oxgate Canal Trail, and city avenue bike lanes.

### `people_paths-07` — Crosswalk striping, stop-bar setback & `give_way` lines
- **Place**: Map-wide (all `avenue*`, `street*`, `main_street*`, `boulevard` looks) | **Kind**: Pedestrian crossing markings | **Source**: `mods/base/ways/ways_look.json:64-68, 123-127, ...`, `core/junctions.gd:46`
- **What is wrong**: 1) Crosswalk stripes are `0.70 m` (`27.6 in`) wide — exceeding MUTCD 11th Ed. §3C.03 maximum `24 in` (`0.61 m`). 2) Stop line sits at `back: 4.3 m` while crosswalk outer edge sits at `0.7 + 2.6 = 3.3 m`, leaving only **`1.0 m` (`3.3 ft`)** setback — below MUTCD §3B.19 minimum **`4 ft` (`1.22 m`)**. 3) Uncontrolled/minor approaches paint a **UK-style broken rectangular `give_way` line (`dash: [0.7, 0.6]`)** instead of US **MUTCD §3B.19 triangular yield ("shark's teeth")** markings!
- **Reference**: MUTCD 11th Ed. §§3C.03 (crosswalk bar width 12–24 in, width ≥ 6 ft / 10 ft preferred), 3B.19 (stop bar ≥ 4 ft ahead of crosswalk; shark's teeth yield lines).
- **Real Midwest examples**: 1) Carmel Main St & Keystone intersections (39.978, -86.128; IndianaMap: 10 ft continental crosswalks, ≥5 ft stop bar setback, triangular yield lines); 2) Terre Haute Wabash Ave (39.467, -87.410; IndianaMap); 3) Battle Creek W Michigan Ave (42.321, -85.180; NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update all street/avenue looks in `mods/base/ways/ways_look.json` and `core/junctions.gd`: set crosswalk `depth: 3.0`, `stripe: 0.5`, `gap: 0.5`, `stop_line.back: 5.0` (1.3 m setback), and replace dashed `give_way` with MUTCD shark's-teeth triangles in `core/ways.gd`.

### `people_paths-08` — Forest paths, desire lines & virtual town footways
- **Place**: Edge forests (`edge_forest.gd`, `west_forest.gd`) & Stanehollow (`footways.json`) | **Kind**: Unpaved trails & rural town walks | **Source**: `mods/base/ways/edge_forest.gd:186-201`, `west_forest.gd:61-75`, `mods/base/people/footways.json`
- **What is wrong**: 1) `edge_forest.gd` and `west_forest.gd` clear trees only around mapped roads/rivers/rail (`11–16 m`) — **0 forest trails or worn desire lines** exist. 2) Stanehollow's 9 block kinds (`footways.json`: `stone_row`, `stone_farm`, `stanehollow_pub`, `chapel`, `shops`, `works`, `quarry_gate`, `yard`, `crusher`) generate virtual `walk_net` roadside lines beside `street_chips` without physical curb-separated sidewalks, leaving pedestrians walking on the 0.07 m rough-kerb chip edge.
- **Reference**: PROWAG §R302; USFS Trail Design Parameters / FHWA Recreational Trails.
- **Real Midwest examples**: 1) Shades / Turkey Run / McCormick's Creek Indiana wooded trails (1.2–2.4 m cleared crushed-stone/dirt paths); 2) Battle Creek Fort Custer trails (42.31, -85.34; NAIP); 3) Historic Indiana quarry towns (Bedford / Ellettsville IN — continuous concrete village sidewalks along main street).
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Add a `footpath` / `trail` way look (1.8–2.4 m crushed stone or packed earth, `kerb: null`) for forest/park trails and connect Stanehollow's main blocks with continuous physical stone-flag sidewalks.

## 4. Complete Census of Non-Street Walking Routes Audited

| Route / System | Source | Count / Length | Walkable Clear Width | Connected to `walk_net.gd`? | Verdict |
|---|---|---|---:|---|---|
| City & Town Pavement Loops | `core/walk_net.gd` (`walknet_region`) | 1,403 loops (849 blocks) | 1.6–6.0 m | Yes (8 disconnected groups) | **FAIL (`WALKNET: FAIL`)** — motorways sever city into 4 islands |
| Missing Placed Blocks | `region.json` (`1053 - 849`) | 204 placed squares | 0 m | **No** | **FAIL** — commercial/town destinations severed |
| Branches Scripted Resident Walks | `tools/branches_walks.py` | 22 loops (10 sites) | 2.0–4.0 m deck/gallery | **No** (`pavement_ring=false`) | Minor — isolated to scripted residents |
| Damhead Promenade | `blocks/damhead_promenade.tscn` | 82 m (`z=-48..34`) | 2.3 m loop / 5.0 m painted | Yes (isolated 2-block island!) | **FAIL (`blocks-01`)** — 30% driveway aprons cross walk |
| Damhead Rowing Switchback | `region.json` (`earthworks[4]`) | 66.5 m (14 pts) | 3.0 m | **No** | Wrong — 8.3% grade needs rest landings & handrails |
| North Arrivals Walks & Path | `mods/base/ways/north_station.gd` | 195 m + 420 m | 2.0 m | **No** | Wrong — narrow for shared use, no DWS/lighting |
| Wend Ferry Landing Walks | `tools/make_ferry.py` | 3 walks (60 / 120 / 70 m) | 3.0 m | Yards only (via station) | Minor — missing edge guardrails & stage DWS |
| Stanehollow Virtual Footways | `mods/base/people/footways.json` | 9 block kinds (12 blocks) | Virtual shoulder line | Yes (Group 7, 12 blocks) | Minor — no physical curb-separated sidewalk on rural links |
| Town Bus Route (`town_line`) | `mods/base/buses/town_line.json` | 1 loop, 6 stops (`2,000 m` / `20` streets on `base:region`; `2,400 m` / `24` streets on `base:city`) | Uses street pavements | Yes (via city sidewalks) | Minor — stops lack ADA boarding pad DWS & curb ramps |
| Forest Trails / Desire Lines | `edge_forest.gd`, `west_forest.gd` | 0 trails | — | No | Minor — none carved yet |
| Bike Lanes / Shared-Use Paths / Greenways | Repo-wide | **0 (0.0 km)** | — | No | **Wrong (`people_paths-06`)** — none exist in-game |

## What We Did Not Check
- Live per-frame NPC `home_walk.py` physics traces (`home_walk.py` is tested via `check_homes.py` H6/H7 which currently fails because player spawn moved to Damhead; `bankwalk`, `kerbwalk`, `kerbs`, `pavewalk`, `footways`, and `walknet_region` were all executed in headless Godot — see `existing_checks.md`).
- Interior building stairways inside `.glb` meshes other than Open City Bank (`bankwalk`).
