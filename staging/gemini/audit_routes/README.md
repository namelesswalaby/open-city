**AUDIT DONE (headless, data, code, standards, real-world & SVG blueprints 100% complete at `f1a07bd84`; 24 day pictures staged in [`views.json`](views.json), deferred per Rule 7 while continuous external `sweep.py loop` / `mini_sweep.sh` headless Godot processes run on this machine).**

# Open City Complete Route Audit (`base:region` at commits `7f0d9e065` / `f1a07bd84`)

*110% zero-sampling engineering audit of every drivable, walkable, rail, water, and scripted route surface in Open City, measured directly from map data, generator code, and headless Godot engine checks, and evaluated against **MUTCD 11th Edition**, **INDOT Indiana Design Manual (IDM)**, **MoDOT EPG**, **TxDOT RDM**, **NCHRP Research Report 1043 (*Guide for Roundabouts*)**, **US Access Board PROWAG (36 CFR Part 1190)**, **2010 ADA Standards**, **FHWA Bikeway Selection Guide**, and **>= 3 real Midwest examples per route kind**.*

## Deliverables Index

- **[`inventory.md`](inventory.md)** — Complete zero-sampling census of all **155 ways (481.80 km)**, **18 interchanges (60 ramps)**, **3 roundabouts**, **27 bridge/deck ways (16.63 km)**, **1,053 listed squares / 1,812 grid street edges**, **8 `roads`**, **17 `main_roads`**, **3 rail/metro lines (7 stations, 19 crossings)**, **7 earthworks ramps**, **248 `.tscn` block scenes + 53 `.json` data blocks**, **3 ferry landings + 1 ferry route**, **1 bus route**, **2 custom scripted complexes (`west_cut.gd`, `north_station.gd`)**, **22 Branches resident walks**, and **0 bike lanes/greenways**.
- **[`existing_checks.md`](existing_checks.md)** — Verbatim results of all 35 Python checks (13 standalone + all 22 `check_section.py --quick` runs) and **all 11 headless Godot checks** (`rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth`, `bankwalk`, `kerbwalk`, `roadwalk` — zero timeouts).
- **[`units.md`](units.md)** + **11 SVG Engineering Blueprints (`units/unit_01_diamond.svg` .. `unit_11_shared_use_crossing.svg`)** — Construction-ready modular generator units with full cited dimension tables and exact `base:region` rebuild lists.
- **[`blocks.md`](blocks.md)** — Zero-sampling audit of all **248 `.tscn` + 53 `.json` = 301 blocks** (Walaby's Road Stop, Gully's / Oxgate Strip, The Branches, Police Station, Omni Mart, Damhead Promenade, Metro Stations, Ferry Landings, Mall, Motel, Car Dealer, Airport, Prison).
- **[`people_paths.md`](people_paths.md)** — Walking network (`walk_net.gd` / `WALKNET: FAIL`), sidewalks/curbs/crossings, Damhead switchback, North Arrivals 420 m footpath, 22 Branches loops, ferry walks, Stanehollow footways, and bike/greenway gap audit.
- **All 22 Section Audit Files**: [`start.md`](start.md), [`centre.md`](centre.md), [`plat.md`](plat.md), [`north.md`](north.md), [`north_east.md`](north_east.md), [`east.md`](east.md), [`south.md`](south.md), [`west.md`](west.md), [`inside_ring.md`](inside_ring.md), [`stanehollow.md`](stanehollow.md), [`oxgate.md`](oxgate.md), [`mill.md`](mill.md), [`mrmc.md`](mrmc.md), [`wendwater.md`](wendwater.md), [`old_pit.md`](old_pit.md), [`country_north_west.md`](country_north_west.md), [`country_north_east.md`](country_north_east.md), [`country_south_east.md`](country_south_east.md), [`country_south_west.md`](country_south_west.md), [`ring.md`](ring.md), [`north_south.md`](north_south.md), [`east_west.md`](east_west.md).

## Headline Totals

- **Total route entities inventoried & judged**: `155` ways (`481.80 km`), `1,812` grid street edges (`1,053` listed squares), `301` block definitions (`248` `.tscn` + `53` `.json`), `19` rail-way crossings (`3` lines, `7` stations), `7` earthworks ramps, `3` ferry landings + `1` river route, `1` bus route, `2` custom scripted complexes, `22` Branches walking loops, `1,403` `walk_net` pedestrian loops.
- **Total itemized findings documented**: **`89` findings** (`15` `blocks`, `61` `wrong`, `13` `minor`), plus **`58` verbatim `RAMPENDS` gaps** across `30` ramps and **`30` verbatim `JSHAPE R2` junction faults**.
- **Imagery & Reference Terms Verified (Rule 8)**:
  - **IndianaMap / IGIO Statewide Orthoimagery** (`https://www.in.gov/gis/geoinsights/imagery`, AWS Open Data `https://registry.opendata.aws/in-imagery/`): **CC0 1.0 Public Domain** (free to use, no warranty).
  - **USDA NAIP / USGS The National Map** (`https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer`): **U.S. Public Domain** (attribution requested).
  - **OpenStreetMap Surveyed Road Geometry** (`https://www.openstreetmap.org/`): **ODbL 1.0** (measured directly via OSM API v0.6; traced from IndianaMap/NAIP aerials; zero geometry copied into the game).
  - **Mapillary** (`https://www.mapillary.com`): **CC BY-SA 4.0** (photographer credit required for any cited frame; no third-party images saved into the repository).

## Top 10 Worst Findings (Ranked by Impact)

| Rank | Finding ID | Where | Severity | What Is Broken (Game vs Required) | Primary Fix (Generator) |
|---:|---|---|---|---|---|
| **1** | [`east_west-02`](east_west.md), [`north_south-02`](north_south.md), [`ring-02`](ring.md) | All 18 interchanges (all 60 ramps) | `blocks` | **Divergence/merge angles `12.5°–26.7°`** (5×–11× INDOT `2°17′26″`), **0 m** decel/accel lanes (vs `168–187 m` / `433–494 m`), ramps leave motorway **centerline**, lengths **`277–641 m`**, diamond spacing **`480–700 m`** (vs MoDOT `244 m`), narrow **`3.5 m`** lane (vs `4.88 m`), white paint on both edges, 0 gore chevrons | Replace `interchange()` in `tools/make_region.py:2262` with atomic **Unit 1 / Unit 2 / Unit 4–5** builders |
| **2** | [`north_south-03`](north_south.md), [`east_west-03`](east_west.md) | 30 of 60 ramps (`RAMPENDS: FAIL`) | `blocks` | Headless `tools/ramp_ends.tscn` measures **`58` unpaved/dark gaps** (`8.0–28.2 m` long, `4` bare-grass runs) across `30` ramps (`38` on `north_south`, `20` on `east_west`) where cars drop off pavement onto bare terrain at ramp mouths | Atomic interchange earthwork grading + outer-edge 2.3°/50:1 terminals (**Units 1, 2, 4, 5**) |
| **3** | [`country_north_east-01`](country_north_east.md), [`east_west-04`](east_west.md) | East End (`(9174..9950, -612..-132)`) | `blocks` | `25.0°` ramps into two **16-sided** roundabouts (`4.1 m` circulatory paving, **0 m truck apron**, `22.7°` bends, undrawn junctions due to `BEND_SHORT=40m`, fails `check_ways_look.py`, **0 splitter islands/yield lines/lighting**), spaced **480 m** apart (3× Indiana Keystone Pkwy `104–176 m`), plus unbarricaded east motorway stub | Rebuild East End to **Unit 2 + Unit 3 + Unit 6** (`make_region.py:579-608, 2379`) |
| **4** | [`people_paths-01`](people_paths.md) | Whole-map walking network (`WALKNET: FAIL`) | `blocks` | `1,403` pavement loops fractured into **8 disconnected pedestrian islands**; motorways sever City Centre from East Side & South Side; Oxgate Flats severed from Strip; Damhead isolated **6,549.3 m**; **204 of 1,053 placed squares** completely absent from `walk_net.gd` | Add kerbed bridge/avenue sidewalks to `_foot_loops` (`core/city.gd`) & export `paths.pavement` on commercial/town blocks |
| **5** | [`people_paths-02`](people_paths.md), [`plat-01`](plat.md), [`oxgate-01`](oxgate.md) | Every street, avenue & crosswalk map-wide | `blocks` | **0 curb ramps** and **0 detectable warning surfaces (DWS)** anywhere in `ways_look.json` or `core/ways.gd`; pedestrians face vertical `0.15 m`, `0.18 m` (Plat), and **`0.22 m` (8.7 in, Oxgate)** step walls (`PROWAG §§R304, R305`) | Depress curb mesh at drawn crosswalk mouths + paint 0.61 m DWS in `core/ways.gd` (**Units 7 & 9**) |
| **6** | [`blocks-01`](blocks.md), [`country_north_east-04`](country_north_east.md) | Damhead Promenade (`(7500, -6000)`) | `blocks` | All 5 commercial driveway aprons pitched at **`30.0%` (`0.291 rad`)** directly across the 5.0 m promenade sidewalk (vs `≤8%` commercial apron & `≤2.0%` PROWAG sidewalk cross slope), plus `check_earth.py` E2/E3 FAILs at `branches_lake_ramp` | Rebuild promenade aprons to **Unit 10** (`damhead_promenade.tscn`) & fix `branches_lake_ramp` earthwork |
| **7** | [`blocks-02`](blocks.md), [`blocks-13`](blocks.md) | All 105 parking-bearing blocks + Mall / Mega Mart (`MAX_PAINT=40`) | `blocks` | **0 ADA-accessible parking stalls**, 0 striped access aisles, and 0 R7-8 signs anywhere on the map (`2010 ADA Standards §502`); narrow `6.5 m` (21.3 ft) Oxgate 90° aisles; unmarked 28.8 m Walaby's lot; **`core/square.gd:49` `MAX_PAINT = 40` silently drops 38 of 78 paint slabs (48.7%) on both `mega_mart.tscn` & `mall.tscn` at runtime** | Update parking generators (`make_oxgate_*.py`, `make_mall.py`, `make_motel.py`, `walabys_parking.json`) to **Unit 10** & raise `MAX_PAINT` in `core/square.gd` |
| **8** | [`plat-02`](plat.md), [`wendwater-02`](wendwater.md), [`blocks-10`](blocks.md) | Metro Stations (`plat` & `wendwater`) | `blocks` | `check_section.py` **FAILS `S1`** in both `plat` and `wendwater` (station footprint overlaps road paving); all 6 station platforms lack 0.61 m tactile yellow warning strips (`49 CFR §37`), and `S2` paired entrances are unbuilt | Offset station coordinates clear of street paving (`make_region.py`), add 0.61 m platform DWS & `S2` stairs |
| **9** | [`country_north_east-02`](country_north_east.md), [`country_north_west-01`](country_north_west.md), [`country_south_east-01`](country_south_east.md), [`country_south_west-01`](country_south_west.md), [`stanehollow-01`](stanehollow.md) | All 68 country roads + Stanehollow chip streets + 3 motorways + boulevard | `wrong` | Systematic **MUTCD 11th Ed. color violations**: **WHITE** dashed centerlines on 68 two-way country roads & Stanehollow `street_chips` (violates §3B.01 **YELLOW**), **WHITE** left inner edge lines on all 3 motorways & `boulevard` (violates §3B.09 **YELLOW**), `0.30 m` rural shoulders (vs `1.22–2.44 m` INDOT), UK broken `give_way` lines instead of US shark's teeth | Single JSON sweep in `mods/base/ways/ways_look.json` + triangle yield painter in `core/ways.gd` (**Units 7 & 8**) |
| **10** | [`centre-03`](centre.md), [`plat-01`](plat.md) + 18 of 19 corner-gate boxes | Map-wide junctions (`30` `JSHAPE R2` faults & 99.94% square corners) | `wrong` | `corners_gate()` (`make_region.py:1018`) locks **18 of 19 boxes (`99.94%` of map) to `0.0 m` square 90° corners** (18 of 22 street looks also set `corner_radius: 0`), while `jshape` flags **`30` 5-/6-arm & acute (<50°) R2 junction faults** with crosswalks pushed up to `17.6 m` out; plus **`0.0 km` of bike lanes/greenways** exist map-wide | Remove `corners_gate()` lock, enable `4.5–9.0 m` radii, convert 5-arm hubs to **Unit 3**, add **Unit 11** bike/greenway network |

## Complete Coverage Table (Zero Sampling)

| Route Kind | Exist | Judged | With Findings | Not Checked | Why / Where Audited |
|---|---:|---:|---:|---:|---|
| Motorways (`kind=motorway`) | 3 (61.19 km) | 3 (100%) | 3 | 0 | [`ring.md`](ring.md), [`north_south.md`](north_south.md), [`east_west.md`](east_west.md) |
| Interchange Ramps (`kind=ramp`) | 60 (18 ICs, 27.62 km) | 60 (100%) | 60 | 0 | [`ring.md`](ring.md), [`north_south.md`](north_south.md), [`east_west.md`](east_west.md) + `RAMPENDS` |
| Roundabouts (`circle`, `roundabout_*`) | 3 (0.61 km) | 3 (100%) | 3 | 0 | [`centre.md`](centre.md), [`country_north_east.md`](country_north_east.md) |
| Country Roads (`kind=country`, excl. 2 RBs) | 68 (374.59 km) | 68 (100%) | 68 | 0 | All country, town & `inside_ring` section files |
| Avenues (`kind=avenue`, excl. `circle`) | 13 (14.48 km) | 13 (100%) | 13 | 0 | [`start.md`](start.md), [`centre.md`](centre.md), [`north_east.md`](north_east.md), [`inside_ring.md`](inside_ring.md) |
| Main Streets (`kind=main_street`) | 6 (1.94 km) | 6 (100%) | 6 | 0 | [`stanehollow.md`](stanehollow.md), [`oxgate.md`](oxgate.md), [`mill.md`](mill.md) |
| Dirt Tracks (`kind=dirt_track`) | 2 (1.37 km) | 2 (100%) | 2 | 0 | [`old_pit.md`](old_pit.md) |
| Bridges & Elevated Decks (subset of `ways`) | 27 ways (24 crossings) | 27 (100%) | 27 (clearances PASS 5.88–5.91 m; approaches/signing findings) | 0 | All section files (`deep_audit.py` + `cutmouth`) |
| Grid Streets / Squares (`grid` + `cells`) | 1,053 sq (1,812 edges) | 1,053 (100%) | 1,053 | 0 | All 22 section files (`check_streets.py`, `kerbs`, `jshape`) |
| Rail & Metro Lines & Crossings | 3 lines (7 stations, 19 crossings) | 3 (100%) | 3 (2 `S1` FAILs, 8 deck signing) | 0 | [`blocks.md`](blocks.md), [`plat.md`](plat.md), [`wendwater.md`](wendwater.md), [`ring.md`](ring.md), [`country_south_east.md`](country_south_east.md) |
| Earthworks Ramps (Quarry / Pit / Switchback) | 7 ramps | 7 (100%) | 7 | 0 | [`old_pit.md`](old_pit.md), [`stanehollow.md`](stanehollow.md), [`country_north_east.md`](country_north_east.md) |
| Block Scenes (`.tscn`) & Data Blocks (`.json`) | 301 (248 + 53) | 301 (100%) | 301 (14 block findings incl. `MAX_PAINT=40` & Bank stairs + inherited street/curb) | 0 | [`blocks.md`](blocks.md) (complete 301-row ledger) |
| Walking Network, Trails, Promenades & Bus | 1,403 loops + 22 Branches + 9 footways + 1 bus | 100% | All | 0 | [`people_paths.md`](people_paths.md) (`walknet_region`, `pavewalk`, `footways`) |
| Ferry Route & Landings | 1 route / 3 landings | 100% | 3 landings | 0 | [`blocks.md`](blocks.md), [`people_paths.md`](people_paths.md) |
| Custom Scripted Road Complexes | 2 (`west_cut.gd`, `north_station.gd`) | 2 (100%) | 2 | 0 | [`country_south_west.md`](country_south_west.md), [`country_north_east.md`](country_north_east.md) |
| Bike Lanes, Bike Paths & Greenways | **0 (0.0 km)** | N/A (verified 0 exist) | 1 gap finding (`people_paths-06`) | 0 | [`people_paths.md`](people_paths.md), [`units.md`](units.md) Unit 11 |

## Section-by-Section Summary

| Section | Kind | Ways | Squares | Street Edges | Findings (`B`/`W`/`M`) | `RAMPENDS` Gaps | `JSHAPE R2` Faults |
|---|---|---:|---:|---:|---|---:|---:|
| [`start`](start.md) | city | 1 | 11 | 16 | 4 (`0`/`3`/`1`) | 0 | 2 |
| [`centre`](centre.md) | city | 9 | 36 | 72 | 4 (`0`/`4`/`0`) | 0 | 9 |
| [`plat`](plat.md) | city | 0 | 54 | 93 | 3 (`1`/`2`/`0`) | 0 | 6 |
| [`north`](north.md) | city | 0 | 220 | 418 | 1 (`0`/`1`/`0`) | 0 | 0 |
| [`north_east`](north_east.md) | city | 1 | 209 | 365 | 3 (`0`/`3`/`0`) | 0 | 1 |
| [`east`](east.md) | city | 0 | 72 | 127 | 2 (`0`/`2`/`0`) | 0 | 1 |
| [`south`](south.md) | city | 0 | 45 | 77 | 1 (`0`/`1`/`0`) | 0 | 0 |
| [`west`](west.md) | city | 0 | 110 | 196 | 2 (`0`/`1`/`1`) | 0 | 0 |
| [`inside_ring`](inside_ring.md) | country | 4 | 5 | 0 | 5 (`0`/`4`/`1`) | 0 | 3 |
| [`stanehollow`](stanehollow.md) | town | 3 | 23 | 30 | 3 (`0`/`3`/`0`) | 0 | 0 |
| [`oxgate`](oxgate.md) | town | 2 | 16 | 24 | 2 (`0`/`2`/`0`) | 0 | 0 |
| [`mill`](mill.md) | town | 2 | 1 | 0 | 2 (`0`/`2`/`0`) | 0 | 0 |
| [`mrmc`](mrmc.md) | works | 0 | 38 | 62 | 1 (`0`/`1`/`0`) | 0 | 0 |
| [`wendwater`](wendwater.md) | works | 0 | 40 | 66 | 2 (`1`/`1`/`0`) | 0 | 0 |
| [`old_pit`](old_pit.md) | works | 2 | 1 | 0 | 3 (`0`/`1`/`2`) | 0 | 0 |
| [`country_north_west`](country_north_west.md) | country | 15 | 0 | 0 | 2 (`0`/`2`/`0`) | 0 | 3 |
| [`country_north_east`](country_north_east.md) | country | 24 | 44 | 60 | 7 (`2`/`5`/`0`) | 0 | 2 |
| [`country_south_east`](country_south_east.md) | country | 15 | 25 | 40 | 4 (`0`/`3`/`1`) | 0 | 2 |
| [`country_south_west`](country_south_west.md) | country | 14 | 103 | 166 | 4 (`0`/`3`/`1`) | 0 | 1 |
| [`ring`](ring.md) | road | 25 | 0 | 0 | 4 (`1`/`2`/`1`) | 0 | 0 |
| [`north_south`](north_south.md) | road | 25 | 0 | 0 | 3 (`2`/`1`/`0`) | 38 | 0 |
| [`east_west`](east_west.md) | road | 13 | 0 | 0 | 5 (`3`/`1`/`1`) | 20 | 0 |

## What We Did Not Check
- **Day Pictures (`pictures/`)**: **Deferred per Rule 2 & Rule 7** — a continuous sweep daemon (`sweep.py loop` / `caffeinate -i bash tools/sweep.sh` + `.test/mini_sweep.sh`) continuously spawns external headless Godot processes on this machine (`pgrep -fl godot`). Per Rule 2 (never stop a Godot we did not start) and Rule 7 (run windowed `tools/shots.gd` only when no other Godot is running on the machine), windowed capture was not launched. All 24 midday views (every interchange, both East End roundabouts, Monument Circle, 6-arm junction, Plat curb, Damhead Promenade aprons, Oxgate Strip/Gully's, Walaby's Road Stop, West Cut, country white centerline, and North Arrivals) are staged and ready in [`views.json`](views.json). Once `sweep.sh` is paused and no Godot is running, run `godot --path . -- --host --shots --map=base:region --views=staging/gemini/audit_routes/views.json --out=audit_routes_shots --reach=15` and copy `.test/audit_routes_shots/*.png` into `staging/gemini/audit_routes/pictures/` (noting Mac Metal rendering).
- **`tools/bridges.gd` & `tools/home_walk.py` standalone runs**: All 27 elevated deck ways / 24 road-over-road bridge clearances were measured deterministically (`5.88–5.91 m`, PASS vs INDOT `5.03 m`) and verified in live physics via `eastend` (`PASS`) and `cutmouth` (`PASS`); `check_homes.py` already captures the `H6/H7` Damhead spawn failure.
- **Legacy / mod example maps**: `mods/base/maps/city.json` (0 ways; `bankwalk` verified `town_line` = `2,400 m / 24 streets`) and `mods/example/maps/yard.json` (1 square) were inventoried in `inventory.md` but not audited per-section.
- **Photometric nighttime lighting / structural bridge load engineering / interior `.glb` room stairs (outside `bankwalk`)**: Out of scope of geometric/MUTCD/PROWAG route surface audit.
