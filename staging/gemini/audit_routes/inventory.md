# Route Inventory — Open City (`base:region` at commit `7f0d9e065`)

*Complete zero-sampling census of every drivable, walkable, rail, water, and scripted route surface in the repository. All counts are derived directly from `mods/base/maps/region.json`, `tools/map_sections.json`, `mods/base/ways/ways_look.json`, `mods/base/blocks/*.tscn|*.json`, `mods/base/districts/*.json`, `mods/base/ferries/wend_ferry.json`, `mods/base/buses/town_line.json`, `mods/base/people/footways.json`, `mods/base/ways/*.gd`, and `tools/branches_walks.py`.*

## How Counts Were Derived

1. **Map ways (`region.json` -> `ways`)**: Iterated all 155 entries in exact array order (`0..154`). Section ownership follows `tools/check_section.py` (`owns_way`): road sections (`ring`, `north_south`, `east_west`) claim their named trunk ways and all ramps matching `<n>_to_*` or `*_to_<n>_<k>`; all remaining ways are owned by the first section in `tools/map_sections.json` containing the plurality of their vertices (using `core/square.gd` square indexing `floor(x/100 + 0.5), floor(z/100 + 0.5)`).
2. **Grid squares & street edges (`region.json` -> `grid`, `cells`, `roads`, `main_roads`)**: Built the union of non-`.` cells in `grid.rows` (`origin` + row/col) and `cells[]` (`1,053` listed squares total; 0 unassigned). Adjacent listed square pairs `(i,j)-(i+1,j)` and `(i,j)-(i,j+1)` yield `1,812` grid street edges (`core/city.gd` / `tools/check_streets.py`). Explicit `roads` (`8` polylines in Oxgate) and `main_roads` (`17` polylines in the city) are counted separately from `region.json`.
3. **Interchanges & roundabouts**: Grouped all `60` ramps into `15` interchanges (14 multi-ramp crossings + the East End half-interchange `col_6_2_bridge x east_west` with 2 ramps feeding 2 roundabouts). All `3` circular ways (`circle`, `roundabout_east_end_north`, `roundabout_east_end_south`) are counted in both `ways` and the roundabouts inventory.
4. **Bridges / decks & earthworks ramps**: Counted every `way` containing explicit 3D `[x, z, y]` deck vertices (excluding `cut` stretches: `27` ways with `16.63 km` of elevated deck, producing `24` grade-separated road-over-road crossings) plus all `7` graded ramps inside `region.json` `earthworks[].ramps`.
5. **Rail / metro lines (`region.json` -> `lines`)**: Counted all `3` lines (`ditch_line`, `quarry_line`, `megacorp_wendwater`), their `7` station blocks, and all `19` 2D line-way intersections classified by `lie` (`open`, `deck`, `under`).
6. **Block scenes & data blocks (`mods/base/blocks/`)**: Scanned all `248` `.tscn` scene blocks (`236` placed on `region.json`, `12` unplaced/library scenes) and all `53` `.json` data blocks (`248 + 53 = 301` block definitions) for drivable/walkable surfaces.
7. **Custom scripted routes, people walking network, transit & water**: Enumerated `mods/base/ways/west_cut.gd` (2 concrete flyover decks + closed motorway turnaround), `mods/base/ways/north_station.gd` (pickup loop, exit drive, 18-space parking gallery, 2 walking paths, crosswalk), `mods/base/ferries/wend_ferry.json` (1 ferry route, 3 landings), `mods/base/buses/town_line.json` (1 automated bus loop), `tools/branches_walks.py` (`22` resident walking loops across 10 Branches sites), `mods/base/people/footways.json` (`9` footway-bearing town block kinds), and `core/walk_net.gd` (runtime pavement-loop walking graph).
8. **Secondary maps in repo (noted for completeness, not the primary audit target)**: `mods/base/maps/city.json` (0 ways, 0 lines, 42×42 grid rows) and `mods/example/maps/yard.json` (0 ways, 0 lines, 1×1 grid row).

## 1. Master Totals by Route Kind

| Route Kind | Source File(s) | Exact Count | Total Length / Scope | Notes |
|---|---|---:|---:|---|
| **Motorways** (`kind=motorway`) | `mods/base/maps/region.json` (`ways`) | 3 | 57.49 km | `ring` (closed, 20.14 km), `north_south` (20.90 km), `east_west` (20.15 km) |
| **Interchange Ramps** (`kind=ramp`) | `mods/base/maps/region.json` (`ways`) | 60 | 26.99 km | 58 `ramp` + 2 `ramp_roundabout` across 15 interchanges |
| **Roundabouts (subset of `ways`)** | `mods/base/maps/region.json` (`ways`) | 3 | 0.61 km | `circle` (`avenue`) + `roundabout_east_end_north`/`_south` (`country`, look `roundabout`) |
| **Country Roads** (`kind=country`, excl. 2 roundabouts) | `mods/base/maps/region.json` (`ways`) | 68 | 386.48 km | Mile grid `col_*`/`row_*`, town links, service & access roads |
| **Avenues** (`kind=avenue`, excl. `circle`) | `mods/base/maps/region.json` (`ways`) | 13 | 7.17 km | 4 downtown (`avenue`), 4 with inline overrides, 5 `avenue_suburb` |
| **Main Streets** (`kind=main_street`) | `mods/base/maps/region.json` (`ways`) | 6 | 2.41 km | Planned town main streets (Oxgate/Stanehollow/Damhead) |
| **Dirt Tracks** (`kind=dirt_track`) | `mods/base/maps/region.json` (`ways`) | 2 | 0.65 km | `old_pit_track` (closed oval), `old_pit_lane` |
| **Subtotal: All `region.json` `ways`** | `mods/base/maps/region.json` (`ways`) | **155** | **481.80 km** | `3 + 60 + 70 + 14 + 6 + 2 = 155` (exact match) |
| **Bridges & Elevated Decks (subset of `ways`)** | `mods/base/maps/region.json` (`ways`) | 27 ways | 9.82 km | 24 grade-separated road-over-road crossings + river/cut spans |
| **Earthworks Ramps / Quarry Haul Roads / Switchback** | `mods/base/maps/region.json` (`earthworks`) | 7 | 572.8 m | 4 Stanehollow quarry haul ramps, 1 Old Pit ramp, 1 Damhead rowing switchback, 1 North Arrivals ramp |
| **Grid Squares (100 m blocks)** | `mods/base/maps/region.json` (`grid` + `cells`) | 1053 | 1,812 street edges | Drawn by `core/square.gd` + 16 district looks (`mods/base/districts/`) |
| **Named Grid `roads` Polylines** | `mods/base/maps/region.json` (`roads`) | 8 | Oxgate street grid | 8 explicit square-edge grid lines in Oxgate (`[-63..59, 76..85]`) |
| **Named Grid `main_roads` Polylines** | `mods/base/maps/region.json` (`main_roads`) | 17 | City arterial grid | 17 ranked arterial grid loops/corridors (speeds 11–12 m/s) |
| **Rail & Metro Lines** | `mods/base/maps/region.json` (`lines`) | 3 | 7 stations, 19 crossings | `ditch_line` (5 under), `quarry_line` (8 deck), `megacorp_wendwater` (6 under) |
| **Block Scenes (`.tscn`)** | `mods/base/blocks/*.tscn` | 248 | 236 placed / 12 unplaced | 173 contain route/parking/walk/stair/platform nodes |
| **Data Blocks (`.json`)** | `mods/base/blocks/*.json` | 53 | 26 placed / 27 unplaced | Procedural street/pavement-ring blocks |
| **Custom Scripted Road/Walk Complexes** | `mods/base/ways/west_cut.gd`, `north_station.gd` | 2 complexes | 2 flyovers, 2 drives, 2 paths, 18-bay lot | West Cut highway closure + flyovers; North Arrivals terminal road & pedestrian network |
| **Walking Network & Resident Loops** | `core/walk_net.gd`, `tools/branches_walks.py`, `mods/base/people/footways.json` | 22 loops + 9 footway kinds + runtime graph | Whole-map pavement graph | Runtime joins pavement loops (`join=26m`, `reach_alone=50m`); 22 scripted Branches walks |
| **Ferry Route & Landings** | `mods/base/ferries/wend_ferry.json`, `blocks/ferry_*.tscn` | 1 route / 3 landings | 3,849 m river run | Coldacre (60 m walk), Yards (120 m walk), The Meet (70 m walk); all 3.0 m wide |
| **Bus Routes** | `mods/base/buses/town_line.json`, `mods/base/scripts/buses.gd` | 1 route | 6 stops, 2,000 m / 20 streets on `base:region` (2,400 m / 24 streets on `base:city`) | Automated driverless bus on city streets |
| **Bike Lanes, Bike Paths, Shared-Use Paths, Greenways** | Repo-wide scan (`mods/base/**/*.json|*.tscn`) | **0** | **0.0 km** | **None exist anywhere in the built game** (planned only in `docs/towns/damhead.md` & `oxgate.md`) |

### Breakdown of `ways` by Look (`mods/base/ways/ways_look.json`)

| Look | Count |
|---|---:|
| `country` | 68 |
| `ramp` | 58 |
| `main_street` | 6 |
| `avenue` | 5 |
| `avenue_suburb` | 5 |
| `avenue+override(beyond,name)` | 4 |
| `motorway` | 3 |
| `dirt_track` | 2 |
| `ramp_roundabout` | 2 |
| `roundabout` | 2 |
| **Total** | **155** |

## 2. Complete Breakdown by All 22 Sections (`tools/map_sections.json`)

| # | Section | Kind | Owned Ways | Listed Squares | Grid Street Edges | Earthworks Ramps | Rail Crossings | Districts Present | Corner Gate (`region.json`) |
|---:|---|---|---:|---:|---:|---:|---:|---|---|
| 1 | [`start`](start.md) | city | 1 | 11 | 16 | 0 | 0 | `downtown`(11) | **ON (`1`)** |
| 2 | [`centre`](centre.md) | city | 9 | 36 | 72 | 0 | 1 | `downtown`(36) | OFF (`0`) |
| 3 | [`plat`](plat.md) | city | 0 | 54 | 93 | 0 | 1 | `downtown`(43), `capitol`(11) | OFF (`0`) |
| 4 | [`north`](north.md) | city | 0 | 220 | 418 | 0 | 0 | `north_side`(220) | OFF (`0`) |
| 5 | [`north_east`](north_east.md) | city | 1 | 209 | 365 | 0 | 0 | `north_east`(209) | OFF (`0`) |
| 6 | [`east`](east.md) | city | 0 | 72 | 127 | 0 | 0 | `east_side`(72) | OFF (`0`) |
| 7 | [`south`](south.md) | city | 0 | 45 | 77 | 0 | 0 | `south_side`(45) | OFF (`0`) |
| 8 | [`west`](west.md) | city | 0 | 110 | 196 | 0 | 0 | `industry`(110) | OFF (`0`) |
| 9 | [`inside_ring`](inside_ring.md) | country | 4 | 5 | 0 | 0 | 1 | `(default)`(5) | OFF (`0`) |
| 10 | [`stanehollow`](stanehollow.md) | town | 3 | 23 | 30 | 4 | 0 | `quarry_town`(16), `(default)`(7) | OFF (`0`) |
| 11 | [`oxgate`](oxgate.md) | town | 2 | 16 | 24 | 0 | 0 | `farm_town`(16) | OFF (`0`) |
| 12 | [`mill`](mill.md) | town | 2 | 1 | 0 | 0 | 0 | `mill_town`(1) | OFF (`0`) |
| 13 | [`mrmc`](mrmc.md) | works | 0 | 38 | 62 | 0 | 0 | `(default)`(38) | OFF (`0`) |
| 14 | [`wendwater`](wendwater.md) | works | 0 | 40 | 66 | 0 | 2 | `(default)`(40) | OFF (`0`) |
| 15 | [`old_pit`](old_pit.md) | works | 2 | 1 | 0 | 1 | 0 | `(default)`(1) | OFF (`0`) |
| 16 | [`country_north_west`](country_north_west.md) | country | 15 | 0 | 0 | 0 | 2 | — | OFF (`0`) |
| 17 | [`country_north_east`](country_north_east.md) | country | 24 | 44 | 60 | 2 | 0 | `(default)`(44) | OFF (`0`) |
| 18 | [`country_south_east`](country_south_east.md) | country | 15 | 25 | 40 | 0 | 4 | `(default)`(25) | OFF (`0`) |
| 19 | [`country_south_west`](country_south_west.md) | country | 14 | 103 | 166 | 0 | 0 | `oxgate_edge`(103) | OFF (`0`) |
| 20 | [`ring`](ring.md) | road | 25 | 0 | 0 | 0 | 4 | — | OFF (`0`) |
| 21 | [`north_south`](north_south.md) | road | 25 | 0 | 0 | 0 | 3 | — | OFF (`0`) |
| 22 | [`east_west`](east_west.md) | road | 13 | 0 | 0 | 0 | 1 | — | OFF (`0`) |
| | **TOTAL** | **22 sections** | **155** | **1053** | **1812** | **7** | **19** | 16 district files | 1 of 19 boxes ON |

## 3. Complete Register of All 155 Ways (`mods/base/maps/region.json`)

| Idx | Way Name | Kind | Look | Owner Section | Lanes | Paved W (m) | Walk W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | Speed (m/s) |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | `ring` | `motorway` | `motorway` | `ring` | 6 | 31.0 | 0.0 | 16891.6 | 0.0 | 6.50 | 16.8 | 260.8 | 31 |
| 1 | `north_south` | `motorway` | `motorway` | `north_south` | 6 | 31.0 | 0.0 | 20689.6 | 625.0 | 3.20 | 0.2 | 12266.1 | 31 |
| 2 | `east_west` | `motorway` | `motorway` | `east_west` | 6 | 31.0 | 0.0 | 19906.4 | 0.0 | 3.21 | 0.3 | 7944.0 | 31 |
| 3 | `circle` | `avenue` | `avenue` | `centre` | 2 | 8.0 | 3.0 | 387.8 | 0.0 | 0.68 | 19.2 | 61.1 | 8 |
| 4 | `avenue_north_east` | `avenue` | `avenue+override(beyond,name)` | `centre` | 4 | 15.0 | 3.0 | 646.0 | 0.0 | 0.17 | 5.5 | 792.5 | 14 |
| 5 | `avenue_south_east` | `avenue` | `avenue+override(beyond,name)` | `centre` | 4 | 15.0 | 3.0 | 646.0 | 0.0 | 0.24 | 5.5 | 792.5 | 14 |
| 6 | `avenue_south_west` | `avenue` | `avenue+override(beyond,name)` | `centre` | 4 | 15.0 | 3.0 | 645.2 | 0.0 | 0.99 | 1.8 | 2346.2 | 14 |
| 7 | `avenue_north_west` | `avenue` | `avenue+override(beyond,name)` | `centre` | 4 | 15.0 | 3.0 | 645.2 | 0.0 | 0.46 | 1.8 | 2346.2 | 14 |
| 8 | `axis_north` | `avenue` | `avenue` | `centre` | 2 | 8.0 | 3.0 | 38.5 | 0.0 | 0.18 | 0.0 | — | 11 |
| 9 | `axis_east` | `avenue` | `avenue` | `centre` | 2 | 8.0 | 3.0 | 38.0 | 0.0 | 0.30 | 0.0 | — | 11 |
| 10 | `axis_south` | `avenue` | `avenue` | `centre` | 2 | 8.0 | 3.0 | 38.5 | 0.0 | 0.10 | 0.0 | — | 11 |
| 11 | `axis_west` | `avenue` | `avenue` | `centre` | 2 | 8.0 | 3.0 | 40.1 | 0.0 | 0.73 | 0.0 | — | 11 |
| 12 | `old_highway` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 12946.5 | 360.0 | 4.89 | 1.3 | 5069.4 | 22 |
| 13 | `row_-6_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 19200.0 | 360.0 | 5.78 | 0.0 | — | 20 |
| 14 | `row_-5_1` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 16000.0 | 360.0 | 5.56 | 0.0 | — | 20 |
| 15 | `row_-4_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 1600.0 | 0.0 | 0.40 | 0.0 | — | 20 |
| 16 | `row_-4_2` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 9600.0 | 360.0 | 5.33 | 0.0 | — | 20 |
| 17 | `row_-4_3` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 1600.0 | 0.0 | 2.40 | 0.0 | — | 20 |
| 18 | `row_-3_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 14400.0 | 705.0 | 4.89 | 0.0 | — | 20 |
| 19 | `row_-3_2` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 1600.0 | 0.0 | 2.00 | 0.0 | — | 20 |
| 20 | `row_-2_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 6400.0 | 0.0 | 1.70 | 0.0 | — | 20 |
| 21 | `row_-2_2` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 4800.0 | 245.0 | 4.90 | 0.0 | — | 20 |
| 22 | `row_-1_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 0.90 | 0.0 | — | 20 |
| 23 | `row_-1_2` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 3200.0 | 0.0 | 0.70 | 0.0 | — | 20 |
| 24 | `row_0_1` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 0.50 | 0.0 | — | 20 |
| 25 | `row_1_1` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 0.20 | 0.0 | — | 20 |
| 26 | `row_1_2` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 0.20 | 0.0 | — | 20 |
| 27 | `row_2_1` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 3200.0 | 0.0 | 0.30 | 0.0 | — | 20 |
| 28 | `row_2_2` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 6400.0 | 0.0 | 1.00 | 0.0 | — | 20 |
| 29 | `row_3_1` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 19200.0 | 700.0 | 4.67 | 0.0 | — | 20 |
| 30 | `row_4_1` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 8000.0 | 0.0 | 2.50 | 0.0 | — | 20 |
| 31 | `row_4_2` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 9600.0 | 360.0 | 4.89 | 0.0 | — | 20 |
| 32 | `row_5_1` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 6400.0 | 0.0 | 0.70 | 0.0 | — | 20 |
| 33 | `row_5_2` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 9600.0 | 360.0 | 5.23 | 0.0 | — | 20 |
| 34 | `row_6_1` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 6400.0 | 0.0 | 0.60 | 0.0 | — | 20 |
| 35 | `row_6_2` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 9600.0 | 360.0 | 5.33 | 0.0 | — | 20 |
| 36 | `col_-6_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 19200.0 | 700.0 | 5.11 | 0.0 | — | 20 |
| 37 | `col_-5_1` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 16000.0 | 360.0 | 5.33 | 0.0 | — | 20 |
| 38 | `col_-4_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 1600.0 | 0.0 | 0.70 | 0.0 | — | 20 |
| 39 | `col_-4_2` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 14400.0 | 360.0 | 5.11 | 0.0 | — | 20 |
| 40 | `col_-3_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 11200.0 | 700.0 | 6.67 | 0.0 | — | 20 |
| 41 | `col_-3_2` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 0.60 | 0.0 | — | 20 |
| 42 | `col_-2_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 6400.0 | 345.0 | 3.24 | 0.0 | — | 20 |
| 43 | `col_-2_2` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 6400.0 | 0.0 | 0.40 | 0.0 | — | 20 |
| 44 | `col_-1_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 0.40 | 0.0 | — | 20 |
| 45 | `col_-1_2` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 1600.0 | 0.0 | 0.40 | 0.0 | — | 20 |
| 46 | `col_0_1` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 0.70 | 0.0 | — | 20 |
| 47 | `col_0_2` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 0.70 | 0.0 | — | 20 |
| 48 | `col_1_1` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 1.10 | 0.0 | — | 20 |
| 49 | `col_1_2` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 0.80 | 0.0 | — | 20 |
| 50 | `col_2_1` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 6400.0 | 0.0 | 1.30 | 0.0 | — | 20 |
| 51 | `col_2_2` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 6400.0 | 0.0 | 0.50 | 0.0 | — | 20 |
| 52 | `col_3_1` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 6400.0 | 0.0 | 2.00 | 0.0 | — | 20 |
| 53 | `col_3_2` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 8000.0 | 0.0 | 0.60 | 0.0 | — | 20 |
| 54 | `col_4_1` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 1600.0 | 0.0 | 2.50 | 0.0 | — | 20 |
| 55 | `col_4_2` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 1600.0 | 245.0 | 5.00 | 0.0 | — | 20 |
| 56 | `col_4_3` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 8000.0 | 0.0 | 1.40 | 0.0 | — | 20 |
| 57 | `col_5_1` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 6400.0 | 0.0 | 7.90 | 0.0 | — | 20 |
| 58 | `col_5_2` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 8000.0 | 0.0 | 2.00 | 0.0 | — | 20 |
| 59 | `col_6_1` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 4800.0 | 0.0 | 2.10 | 0.0 | — | 20 |
| 60 | `col_6_2` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 1020.6 | 0.0 | 0.30 | 0.0 | — | 20 |
| 61 | `col_6_2_bridge` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 445.0 | 362.5 | 4.67 | 0.0 | — | 20 |
| 62 | `col_6_2_south` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 9664.4 | 0.0 | 1.60 | 0.0 | — | 20 |
| 63 | `mill_town_street_ew` | `country` | `country` | `mill` | 2 | 7.6 | 0.0 | 200.0 | 0.0 | 3.00 | 0.0 | — | 11 |
| 64 | `mill_town_street_ns` | `country` | `country` | `mill` | 2 | 7.6 | 0.0 | 200.0 | 0.0 | 3.90 | 0.0 | — | 11 |
| 65 | `mill_town_link` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 1118.0 | 0.0 | 4.72 | 0.1 | 49536.6 | 14 |
| 66 | `mill_town_bridge` | `country` | `country` | `country_north_west` | 2 | 7.6 | 0.0 | 1746.4 | 330.0 | 3.34 | 0.2 | 9282.7 | 14 |
| 67 | `lake_town_street_ew` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 400.0 | 0.0 | 0.40 | 0.0 | — | 11 |
| 68 | `lake_town_street_ns` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 400.0 | 0.0 | 2.40 | 0.0 | — | 11 |
| 69 | `lake_town_link` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 500.0 | 0.0 | 2.15 | 0.0 | — | 14 |
| 70 | `quarry_town_street_ew` | `main_street` | `main_street` | `stanehollow` | 2 | 14.0 | 3.7 | 400.0 | 0.0 | 1.70 | 0.0 | — | 11 |
| 71 | `quarry_town_street_ns` | `main_street` | `main_street` | `stanehollow` | 2 | 14.0 | 3.7 | 400.0 | 0.0 | 0.80 | 0.0 | — | 11 |
| 72 | `quarry_town_link` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 922.0 | 0.0 | 2.07 | 0.1 | 74375.1 | 14 |
| 73 | `farm_town_street_ew` | `main_street` | `main_street` | `oxgate` | 2 | 14.0 | 3.7 | 400.0 | 0.0 | 0.20 | 0.0 | — | 11 |
| 74 | `farm_town_street_ns` | `main_street` | `main_street` | `oxgate` | 2 | 14.0 | 3.7 | 400.0 | 0.0 | 0.30 | 0.0 | — | 11 |
| 75 | `farm_town_link` | `country` | `country` | `country_south_west` | 2 | 7.6 | 0.0 | 1562.0 | 0.0 | 0.08 | 0.0 | — | 14 |
| 76 | `lake_road` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 6976.2 | 315.0 | 7.65 | 15.5 | 300.0 | 20 |
| 77 | `quarry_road` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 5503.5 | 0.0 | 2.32 | 0.1 | 23766.8 | 20 |
| 78 | `west_bridge` | `avenue` | `avenue_suburb` | `inside_ring` | 2 | 8.0 | 1.6 | 600.0 | 470.0 | 4.57 | 0.0 | — | 11 |
| 79 | `north_west_bridge` | `avenue` | `avenue_suburb` | `inside_ring` | 2 | 8.0 | 1.6 | 700.0 | 340.0 | 4.92 | 0.0 | — | 11 |
| 80 | `crescent` | `avenue` | `avenue_suburb` | `north_east` | 2 | 8.0 | 1.6 | 2331.9 | 0.0 | 0.10 | 4.5 | 1471.6 | 13 |
| 81 | `damhead_terrace` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 1113.2 | 0.0 | 6.00 | 14.4 | 98.5 | 9 |
| 82 | `damhead_service` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 1187.2 | 0.0 | 8.71 | 8.4 | 203.8 | 9 |
| 83 | `branches_lake_ramp` | `country` | `country` | `country_north_east` | 2 | 7.6 | 0.0 | 187.8 | 0.0 | 9.02 | 8.1 | 188.6 | 7 |
| 84 | `omni_mart_access` | `country` | `country` | `inside_ring` | 2 | 7.6 | 0.0 | 39.6 | 0.0 | 0.01 | 0.0 | — | 6 |
| 85 | `walabys_entry` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 632.0 | 0.0 | 1.50 | 0.0 | — | 9 |
| 86 | `walabys_service` | `country` | `country` | `country_south_east` | 2 | 7.6 | 0.0 | 520.0 | 0.0 | 1.80 | 0.0 | — | 9 |
| 87 | `col_-3_1_to_east_west_1` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 458.6 | 0.0 | 0.48 | 14.9 | 251.7 | 16 |
| 88 | `col_-3_1_to_east_west_2` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 458.5 | 0.0 | 0.43 | 14.9 | 251.7 | 16 |
| 89 | `east_west_to_col_-3_1_1` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 445.4 | 0.0 | 0.49 | 14.4 | 222.2 | 16 |
| 90 | `east_west_to_col_-3_1_2` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 445.6 | 0.0 | 0.54 | 14.3 | 223.5 | 16 |
| 91 | `col_-4_2_to_east_west_1` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 457.9 | 0.0 | 0.54 | 13.4 | 245.5 | 16 |
| 92 | `col_-4_2_to_east_west_2` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 457.8 | 0.0 | 0.63 | 13.5 | 243.8 | 16 |
| 93 | `east_west_to_col_-4_2_1` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 446.4 | 0.0 | 0.81 | 14.4 | 222.0 | 16 |
| 94 | `east_west_to_col_-4_2_2` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 446.5 | 0.0 | 0.63 | 14.2 | 225.7 | 16 |
| 95 | `col_6_2_to_east_west_1` | `ramp` | `ramp_roundabout` | `east_west` | 1 | 6.5 | 0.0 | 457.6 | 0.0 | 0.20 | 14.5 | 201.7 | 16 |
| 96 | `east_west_to_col_6_2_1` | `ramp` | `ramp_roundabout` | `east_west` | 1 | 6.5 | 0.0 | 427.7 | 0.0 | 0.31 | 14.3 | 214.7 | 16 |
| 97 | `north_south_to_east_west_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 541.7 | 0.0 | 3.75 | 14.1 | 442.0 | 20 |
| 98 | `north_south_to_east_west_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 541.8 | 0.0 | 3.16 | 14.0 | 443.1 | 20 |
| 99 | `east_west_to_north_south_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 509.1 | 0.0 | 4.65 | 13.2 | 370.0 | 20 |
| 100 | `east_west_to_north_south_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 509.3 | 0.0 | 4.17 | 13.1 | 371.6 | 20 |
| 101 | `ring_to_east_west_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 458.3 | 0.0 | 2.08 | 11.6 | 274.1 | 20 |
| 102 | `ring_to_east_west_2` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 348.0 | 0.0 | 2.22 | 13.7 | 116.1 | 20 |
| 103 | `east_west_to_ring_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 568.2 | 0.0 | 1.78 | 10.2 | 354.7 | 20 |
| 104 | `east_west_to_ring_2` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 640.7 | 0.0 | 1.82 | 1.6 | 2026.0 | 20 |
| 105 | `ring_to_east_west_3` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 395.6 | 0.0 | 2.97 | 13.4 | 258.0 | 20 |
| 106 | `ring_to_east_west_4` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 442.7 | 0.0 | 3.37 | 4.0 | 896.6 | 20 |
| 107 | `east_west_to_ring_3` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 277.1 | 0.0 | 4.19 | 14.6 | 89.5 | 20 |
| 108 | `east_west_to_ring_4` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 331.0 | 0.0 | 3.28 | 12.6 | 215.8 | 20 |
| 109 | `ring_to_lake_road_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 586.5 | 0.0 | 1.09 | 3.3 | 1069.9 | 20 |
| 110 | `ring_to_lake_road_2` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 584.9 | 0.0 | 1.34 | 5.5 | 646.7 | 20 |
| 111 | `lake_road_to_ring_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 429.0 | 0.0 | 1.84 | 11.2 | 289.4 | 20 |
| 112 | `lake_road_to_ring_2` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 429.8 | 0.0 | 1.92 | 12.8 | 253.7 | 20 |
| 113 | `ring_to_north_south_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 544.7 | 0.0 | 0.19 | 5.6 | 609.8 | 20 |
| 114 | `ring_to_north_south_2` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 530.2 | 0.0 | 0.09 | 7.2 | 459.2 | 20 |
| 115 | `north_south_to_ring_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 486.1 | 0.0 | 0.31 | 10.3 | 335.7 | 20 |
| 116 | `north_south_to_ring_2` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 502.4 | 0.0 | 0.30 | 8.4 | 426.7 | 20 |
| 117 | `ring_to_north_south_3` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 531.8 | 0.0 | 4.09 | 8.2 | 404.6 | 20 |
| 118 | `north_south_to_ring_3` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 516.1 | 0.0 | 3.65 | 6.7 | 476.0 | 20 |
| 119 | `row_-3_1_to_north_south_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 446.6 | 0.0 | 0.79 | 14.3 | 224.0 | 16 |
| 120 | `row_-3_1_to_north_south_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 446.6 | 0.0 | 0.57 | 14.3 | 223.3 | 16 |
| 121 | `north_south_to_row_-3_1_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 457.7 | 0.0 | 0.83 | 13.5 | 242.6 | 16 |
| 122 | `north_south_to_row_-3_1_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 457.7 | 0.0 | 0.82 | 13.6 | 241.3 | 16 |
| 123 | `row_-5_1_to_north_south_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 447.0 | 0.0 | 1.75 | 14.3 | 223.6 | 16 |
| 124 | `row_-5_1_to_north_south_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 446.9 | 0.0 | 1.71 | 14.3 | 224.6 | 16 |
| 125 | `north_south_to_row_-5_1_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 457.4 | 0.0 | 2.04 | 13.6 | 242.0 | 16 |
| 126 | `north_south_to_row_-5_1_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 457.3 | 0.0 | 1.99 | 13.3 | 245.5 | 16 |
| 127 | `row_3_1_to_north_south_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 451.3 | 0.0 | 0.38 | 14.0 | 230.9 | 16 |
| 128 | `row_3_1_to_north_south_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 451.6 | 0.0 | 0.58 | 14.0 | 231.5 | 16 |
| 129 | `north_south_to_row_3_1_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 452.9 | 0.0 | 0.58 | 13.8 | 235.2 | 16 |
| 130 | `north_south_to_row_3_1_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 453.2 | 0.0 | 0.38 | 13.8 | 235.9 | 16 |
| 131 | `row_5_2_to_north_south_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 454.5 | 0.0 | 0.84 | 13.7 | 238.0 | 16 |
| 132 | `row_5_2_to_north_south_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 454.9 | 0.0 | 0.92 | 13.6 | 239.4 | 16 |
| 133 | `north_south_to_row_5_2_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 449.6 | 0.0 | 0.57 | 14.2 | 227.5 | 16 |
| 134 | `north_south_to_row_5_2_2` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 450.0 | 0.0 | 0.61 | 14.1 | 228.8 | 16 |
| 135 | `old_highway_to_ring_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 404.2 | 0.0 | 1.21 | 12.0 | 298.9 | 16 |
| 136 | `old_highway_to_ring_2` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 394.0 | 0.0 | 1.01 | 11.0 | 316.0 | 16 |
| 137 | `ring_to_old_highway_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 399.7 | 0.0 | 0.70 | 12.2 | 290.9 | 16 |
| 138 | `ring_to_old_highway_2` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 388.1 | 0.0 | 0.98 | 11.7 | 291.0 | 16 |
| 139 | `ring_to_quarry_road_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 569.7 | 0.0 | 2.04 | 3.8 | 893.0 | 20 |
| 140 | `quarry_road_to_ring_1` | `ramp` | `ramp` | `ring` | 1 | 6.5 | 0.0 | 513.6 | 0.0 | 3.07 | 6.9 | 471.1 | 20 |
| 141 | `north_south_to_plat_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 434.9 | 0.0 | 0.00 | 14.5 | 114.6 | 16 |
| 142 | `plat_to_north_south_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 298.3 | 0.0 | 0.00 | 13.5 | 98.9 | 16 |
| 143 | `east_bridge` | `avenue` | `avenue_suburb` | `start` | 2 | 8.0 | 1.6 | 400.0 | 260.0 | 6.00 | 0.0 | — | 11 |
| 144 | `north_south_to_east_side_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 224.6 | 0.0 | 0.09 | 13.9 | 102.8 | 16 |
| 145 | `east_side_to_north_south_1` | `ramp` | `ramp` | `north_south` | 1 | 6.5 | 0.0 | 270.1 | 0.0 | 0.00 | 10.4 | 211.9 | 16 |
| 146 | `south_bridge` | `avenue` | `avenue_suburb` | `inside_ring` | 2 | 8.0 | 1.6 | 400.0 | 240.0 | 1.94 | 0.0 | — | 11 |
| 147 | `east_west_to_south_side_1` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 391.4 | 0.0 | 2.78 | 3.5 | 646.0 | 16 |
| 148 | `south_side_to_east_west_1` | `ramp` | `ramp` | `east_west` | 1 | 6.5 | 0.0 | 260.3 | 0.0 | 3.95 | 13.7 | 155.6 | 16 |
| 149 | `roundabout_east_end_north` | `country` | `roundabout` | `country_north_east` | 1 | 4.1 | 0.0 | 109.4 | 0.0 | 0.15 | 22.7 | 17.4 | 7 |
| 150 | `roundabout_east_end_south` | `country` | `roundabout` | `country_north_east` | 1 | 4.1 | 0.0 | 109.4 | 0.0 | 0.31 | 22.7 | 17.4 | 7 |
| 151 | `old_pit_track` | `dirt_track` | `dirt_track` | `old_pit` | 2 | 10.0 | 0.0 | 526.7 | 0.0 | 2.06 | 18.1 | 64.7 | 12 |
| 152 | `old_pit_lane` | `dirt_track` | `dirt_track` | `old_pit` | 2 | 10.0 | 0.0 | 123.2 | 0.0 | 1.10 | 0.2 | 9486.5 | 10 |
| 153 | `stanehollow_station_road` | `main_street` | `main_street` | `stanehollow` | 2 | 14.0 | 3.7 | 222.2 | 0.0 | 1.10 | 0.0 | — | 9 |
| 154 | `north_arrivals` | `main_street` | `main_street` | `country_north_east` | 2 | 14.0 | 3.7 | 588.1 | 0.0 | 1.61 | 12.3 | 121.0 | 10 |

## 4. Complete Register of All 18 Interchanges (All 60 Ramps)

| # | Interchange | Owner Section | Center `(x, z)` | Ramps | Ramp Lengths (m) | Motorway Angles (°) | Termini Spacing (m) | Bridge Clearance (m) | Max Ramp Grade (%) |
|---:|---|---|---|---:|---|---|---:|---:|---:|
| 1 | `col_-3_1_x_east_west` | `east_west` | `(-4850, 407)` | 4 | 459, 458, 445, 446 | 12.7, 12.7, 12.7, 12.7 | 480.0 | 8.40 | 0.54 |
| 2 | `col_-4_2_x_east_west_1` | `east_west` | `(-6450, 465)` | 4 | 458, 458, 446, 446 | 12.5, 12.5, 12.7, 12.7 | 480.0 | 5.90 | 0.81 |
| 3 | `east_west_x_north_south` | `north_south` | `(398, 164)` | 4 | 542, 542, 509, 509 | 17.0, 16.9, 16.9, 17.0, 17.0, 17.0, 16.9, 17.0 | System / Split | 5.90 | 4.65 |
| 4 | `east_west_x_ring_1` | `ring` | `(-2475, 306)` | 4 | 458, 348, 568, 641 | 22.2, 22.0, 22.0, 22.1, 21.9, 21.7, 22.6, 21.2 | System / Split | 5.90 | 2.22 |
| 5 | `east_west_x_ring_2` | `ring` | `(1966, 80)` | 4 | 396, 443, 277, 331 | 25.0, 25.1, 23.7, 26.7, 25.0, 24.1, 25.0, 25.1 | System / Split | 5.91 | 4.19 |
| 6 | `lake_road_x_ring` | `ring` | `(2344, -2162)` | 4 | 586, 585, 429, 430 | 22.0, 26.6, 17.4, 22.0 | 700.0 | 5.89 | 1.92 |
| 7 | `north_south_x_ring_1` | `ring` | `(500, -3365)` | 4 | 545, 530, 486, 502 | 21.3, 22.0, 22.1, 21.9, 22.0, 22.7, 22.0, 21.9 | System / Split | 5.89 | 0.31 |
| 8 | `north_south_x_ring_2` | `ring` | `(365, 1693)` | 2 | 532, 516 | 22.8, 22.1, 21.9, 21.5 | System / Split | 5.91 | 4.09 |
| 9 | `north_south_x_row_-3_1` | `north_south` | `(548, -4850)` | 4 | 447, 447, 458, 458 | 12.8, 12.7, 12.6, 12.5 | 480.0 | 5.90 | 0.83 |
| 10 | `north_south_x_row_-5_1` | `north_south` | `(653, -8050)` | 4 | 447, 447, 457, 457 | 12.6, 12.8, 12.5, 12.7 | 480.0 | 5.90 | 2.04 |
| 11 | `north_south_x_row_3_1` | `north_south` | `(327, 4750)` | 4 | 451, 452, 453, 453 | 12.7, 12.6, 12.7, 12.6 | 480.0 | 5.90 | 0.58 |
| 12 | `north_south_x_row_5_2` | `north_south` | `(342, 7950)` | 4 | 454, 455, 450, 450 | 12.7, 12.5, 12.7, 12.6 | 480.0 | 5.91 | 0.92 |
| 13 | `old_highway_x_ring` | `ring` | `(-1840, -2898)` | 4 | 404, 394, 400, 388 | 25.0, 25.0, 24.9, 24.9 | 479.9 | 5.91 | 1.21 |
| 14 | `quarry_road_x_ring` | `ring` | `(1842, 1250)` | 2 | 570, 514 | 21.9, 23.4 | System / Split | 5.91 | 3.07 |
| 15 | `col_6_2_bridge_x_east_west (East End)` | `east_west` | `(9550, -372)` | 2 | 458, 428 | 29.5, 29.9 | 480.0 | 5.88 | 0.31 |
| 16 | `north_south_x_plat (Urban Half-IC)` | `north_south` | `(425, -800)` | 2 | 435, 298 | 10.7, 12.0 | 100.0 | At-grade / Cut | 0.00 |
| 17 | `north_south_x_east_bridge (East Side Half-IC)` | `north_south` | `(414, -450)` | 2 | 225, 270 | 18.5, 16.7 | System / Split | 5.90 | 0.09 |
| 18 | `east_west_x_south_bridge (South Side Half-IC)` | `east_west` | `(-250, 198)` | 2 | 391, 260 | 12.7, 18.4 | System / Split | 5.90 | 3.95 |
| | **TOTAL** | **18 interchanges** | | **60** | | | | | |

## 5. Complete Register of Rail Lines, Earthworks Ramps, Ferry & Custom Complexes

### 5.1 Rail & Metro Lines (`region.json` -> `lines`)
| Line | Kind | Points | Length (m) | Stations | `lie` Segments | Road Crossings (by `lie`) |
|---|---|---:|---:|---|---|---|
| `ditch_line` | `metro` | 141 | 2615.9 | `yards` (`base:station_open`), `south_ditch` (`base:station_under`), `college_hill` (`base:station_open`) | `open[0..50], under[50..98], open[98..140]` | under: 5 |
| `quarry_line` | `metro` | 428 | 8460.6 | `stanehollow` (`base:stanehollow_station`), `stanehollow_quarry` (`base:stanehollow_quarry_station`) | `open[0..15], deck[15..52], open[52..217], deck[217..231], open[231..244], deck[244..258], open[258..317], deck[317..338], open[338..352], deck[352..375], open[375..427]` | deck: 8 |
| `megacorp_wendwater` | `megacorp` | 405 | 8011.7 | `megacorp_tower_north` (`base:megacorp_tower_station`), `megacorp_wendwater` (`base:wendwater_station`) | `under[0..404]` | under: 6 |

### 5.2 Earthworks Ramps (`region.json` -> `earthworks[].ramps`)
| # | Earthwork | Section | Width (m) | Length (m) | Max Grade (%) | Start `(x, z, y)` | End `(x, z, y)` |
|---:|---|---|---:|---:|---:|---|---|
| 1 | `old_pit` ramp 0 | `old_pit` | 12.0 | 94.2 | 10.72 | `[6050.0, 4735.0, 35.6]` | `[6050.1, 4640.8, 25.5]` |
| 2 | `stanehollow_quarry` ramp 0 | `stanehollow` | 10.0 | 93.6 | 8.67 | `[7448.0, 5444.0, 66.1]` | `[7470.0, 5360.0, 58.0]` |
| 3 | `stanehollow_quarry` ramp 1 | `stanehollow` | 10.0 | 130.5 | 9.20 | `[7484.0, 5350.0, 58.0]` | `[7495.0, 5480.0, 46.0]` |
| 4 | `stanehollow_quarry` ramp 2 | `stanehollow` | 10.0 | 75.0 | 10.00 | `[7500.0, 5510.0, 46.0]` | `[7545.0, 5450.0, 38.5]` |
| 5 | `stanehollow_quarry` ramp 3 | `stanehollow` | 10.0 | 55.0 | 10.00 | `[7600.0, 5470.0, 38.5]` | `[7600.0, 5525.0, 33.0]` |
| 6 | `damhead_rowing_bank` ramp 0 | `country_north_east` | 3.0 | 66.5 | 8.33 | `[6519.75, -5474.0, 30.55]` | `[6519.75, -5455.0, 34.0]` |
| 7 | `north_arrivals` ramp 0 | `country_north_east` | 10.0 | 58.0 | 2.59 | `[750, -10379.5, 28.0]` | `[808, -10379.5, 29.5]` |

### 5.3 Ferry Landings (`mods/base/ferries/wend_ferry.json`)
| Landing | Block | Cell | Berth `(x, z)` | Land End `(x, z)` | Walk Length × Width | Deck Y (m) |
|---|---|---|---|---|---|---:|
| Coldacre | `base:ferry_coldacre` | `[-22, -26]` | `[-2235.0, -2560.0]` | `[-2164.0, -2560.0]` | 60 m × 3.0 m | 2.1 |
| Yards | `base:ferry_yards` | `[-9, -3]` | `[-914.0, -266.0]` | `[-783.0, -266.0]` | 120 m × 3.0 m | 2.1 |
| The Meet | `base:ferry_meet` | `[-9, 10]` | `[-872.0, 1000.0]` | `[-953.0, 1000.0]` | 70 m × 3.0 m | 2.1 |

### 5.4 Custom Scripted Route Complexes
- **`mods/base/ways/west_cut.gd`** (`country_south_west`, squares `[-100,6]..[-98,6]`): 2 custom concrete flyover decks (`Flyovers`), torn-up motorway end + turnaround median gap (`east_west` westbound closure), 10 concrete Jersey barricades with red/white chevrons, `TURN AROUND` overhead gantry & `FREEWAY ENDS 1 MILE` sign.
- **`mods/base/ways/north_station.gd`** (`country_north_east`, North Arrivals at `x=744..981, z=-10450..-9650`, datum `y=29.5 m`): 1 one-way pickup `loop` (5.25 m wide, R=28 m), 1 exit `drive` (7.1 m wide, R=24 m / 12 m), 18-space parking gallery (20.4 × 76 m, 4.0 m stall pitch), pickup apron, 2 pedestrian walks (`2.0 m` wide, including 420 m trail to The Plat), 1 marked crosswalk (`2.68 m` wide, 8 stripes × `0.41 m`), 1 stop bar (`0.43 m`), custom `STOP` & `YIELD` signs.
- **`tools/branches_walks.py`**: `22` scripted resident walking loops across 10 Branches sites (`W1..W4`, `E1..E4`, `north`, `south`), plus `mods/base/people/footways.json` (`9` footway-enabled block kinds: `base:stone_row`, `base:stone_farm`, `base:stanehollow_pub`, `base:stanehollow_chapel`, `base:stanehollow_shops`, `base:stanehollow_works`, `base:quarry_gate`, `base:quarry_yard`, `base:quarry_crusher`) and `mods/base/buses/town_line.json` (`1` driverless bus route, 6 stops within 800 m of `(0,0)`).

## What We Did Not Check in This Inventory
- Runtime-generated dynamic citizen desire paths (none are stored in map data; see `people_paths.md` for runtime walknet analysis).
- `mods/base/maps/city.json` (legacy/test city grid with 0 ways and 0 lines) and `mods/example/maps/yard.json` (1-square mod example) are listed for completeness but excluded from the `base:region` per-section audit files.
