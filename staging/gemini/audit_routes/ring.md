# Section Route Audit: `ring` (`road`)

*Zero-sampling route audit of section `ring` (`tools/map_sections.json`, kind `road`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `25` (`28.16 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `0` squares / `0` grid street edges
- **District looks present**: None (open country / road section)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `4`
- **`tools/check_section.py ring --quick`**: exit `0` — `SECTION ring: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `0`

## 2. Day Pictures (Staged in `views.json` — Pending Clear Machine per Rule 7)

> *Not yet captured: external `wt_sweep` headless Godot processes were running continuously on this machine during this session. Per Rule 7, windowed `tools/shots.gd` was not launched and no external Godot process was stopped. All views below are staged in [`views.json`](views.json) (midday `hour=11.5`, Mac Metal renderer).*

- Staged view `05_ring_ew_west_ic_aerial` (`views.json`): Ring × East-West west system interchange aerial: 22° ramps, 348–641 m lengths (Metal)
- Staged view `06_ring_ew_east_ic_aerial` (`views.json`): Ring × East-West east interchange aerial: 25° short ramps, min R=89.5 m (Metal)
- Staged view `07_ring_ns_north_ic_aerial` (`views.json`): Ring × North-South north interchange aerial: 22° centerline merges (Metal)
- Staged view `08_ring_ns_south_half_ic_aerial` (`views.json`): Ring × North-South south half-interchange (2 ramps, 5.55% grade) aerial (Metal)
- Staged view `12_ring_lakeroad_ic_aerial` (`views.json`): Ring × Lake Road interchange aerial: 700 m termini spacing (Metal)
- Staged view `13_ring_oldhwy_ic_aerial` (`views.json`): Ring × Old Highway interchange aerial: 25° ramps, 480 m spacing (Metal)
- Staged view `14_ring_quarry_half_ic_aerial` (`views.json`): Ring × Quarry Road half-interchange (2 ramps only) aerial (Metal)

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `ring-01` | `ring` | All along `ring` (16.89 km) | `wrong` | `measured` | 1) **White left/inner edge line** (`ways_look |
| `ring-02` | 24 interchange ramps on `ring` | All 24 ramps owned by `ring` | `blocks` | `measured` | 1) **Divergence/merge angles = `17 |
| `ring-03` | `north_south_x_ring_2` (2 ramps) & `quarry_road_x_ring` (2 ramps) + `lake_road_x_ring` (700 m spacing) | `(365, 1693)` (`north_south_x_ring_2`) & `(1880, 1280)` (`quarry_road_x_ring`) | `wrong` | `measured` | 1) `north_south_x_ring_2` and `quarry_road_x_ring` only built **2 of 4 ramps** (`partial=True` river-proximity fallback) |
| `ring-04` | `quarry_line` over `east_west_to_ring_4`, `quarry_line` over `ring_to_east_west_3`, `quarry_line` over `ring` | `3` elevated rail viaduct crossing(s) in `ring` (min clearance `5.80 m`) | `minor` | `measured` | All `3` `quarry_line` crossings in `ring` are grade-separated viaducts with **`5 |

### `ring-01` — `ring`
- **Place**: All along `ring` (16.89 km) | **Kind**: Motorway (`kind=motorway`, 6 lanes, `speed=31 m/s` / 69.3 mph) | **Source**: `mods/base/ways/ways_look.json:4-27`, `core/ways.gd:54`, `mods/base/maps/region.json` (`ways[0]`)
- **What is wrong**: 1) **White left/inner edge line** (`ways_look.json:12`, `#e8e6df`) on a divided motorway — MUTCD mandates **SOLID YELLOW** left edge line. 2) Lane width `3.50 m` (`11.5 ft`, `core/ways.gd:54`) is below INDOT freeway standard **`3.66 m` (`12.0 ft`)**. 3) Zero overhead interchange EXIT guide signs (`MUTCD Part 2E`). 4) Max vertex bend `16.8°` (`0` bends >20°), min curve radius `260.8 m`, max grade `6.5%`.
- **Reference**: MUTCD 11th Ed. §§3B.09 (yellow left edge line on divided highways), 2E (freeway exit guide signs) (https://mutcd.fhwa.dot.gov/); INDOT IDM Ch. 53 (12 ft freeway lanes, ≤4% grade).
- **Real Midwest examples**: 1) US 31 & E 161st St, Westfield IN (40.0228, -86.1355; OSM/IndianaMap 2024: diverge **2.9°–3.0°**, merge **4.4°**, termini spacing **213.3 m**); 2) Keystone Pkwy & E 116th/126th St, Carmel IN (39.9560/-86.1155 & 39.9708/-86.1155; OSM/IndianaMap 2024: diverge/merge **2.1°–5.5°**, teardrop spacing **104–176 m**); 3) I-70 & US 41 Exit 7, Terre Haute IN (39.4310, -87.4125; OSM/IndianaMap 2024: diamond ramps **261–394 m**, merge/diverge **4.3°–9.2°**).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Change `motorway.paint` inner line color in `mods/base/ways/ways_look.json:12` from `#e8e6df` to MUTCD yellow `#f2c12e`; support `lane_width: 3.66` per kind in `core/ways.gd`; add Part 2E overhead guide sign gantries upstream of every exit on `ring`.
- **Picture**: Not taken yet — staged view `05_ring_ew_west_ic_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `ring-02` — 24 interchange ramps on `ring`
- **Place**: All 24 ramps owned by `ring` | **Kind**: Interchange ramps (`kind=ramp`) | **Source**: `tools/make_region.py:568, 2262-2405`, `mods/base/ways/ways_look.json:29-49, 545`
- **What is wrong**: 1) **Divergence/merge angles = `17.4°–26.7°`** (5× to 11× sharper than INDOT IDM Ch. 48 standard **`2°17′26″` / 2–5°**). 2) Every ramp branches from the motorway **centerline** with **0 m** deceleration/acceleration lane (INDOT Fig. 48-4 requires **168–187 m** decel & **433–494 m** accel at 70 mph). 3) Extreme ramp lengths **`277–641 m`** driven by oversized 480–700 m diamond termini spacing (vs MoDOT **244 m / 800 ft**). 4) Narrow single-lane width **`3.5 m`** (`6.5 m` paved total) vs INDOT **`4.88 m` (16 ft)** lane + `2.44 m` R / `1.22 m` L shoulders (`8.53 m` total). 5) **White paint on BOTH edges** (`ways_look.json:35`, missing **YELLOW** left edge line per MUTCD §3B.09) and **0 gore chevron markings** (`§3B.05`). 6) Max grade `4.19%` on `east_west_to_ring_3`; sharpest radius `89.5 m` on `east_west_to_ring_3`.
- **Reference**: INDOT IDM Ch. 48 (§48-4: 2°17′26″ diverge, 50:1 merge, Fig. 48-4 accel/decel lengths, 16 ft ramp lane + 8/4 ft shoulders); MoDOT EPG §234.2 (800 ft diamond spacing); TxDOT RDM §15.7.7; MUTCD 11th Ed. §§3B.05, 3B.07, 3B.09.
- **Real Midwest examples**: 1) US 31 & E 161st St, Westfield IN (40.0228, -86.1355; OSM/IndianaMap 2024: diverge **2.9°–3.0°**, merge **4.4°**, termini spacing **213.3 m**); 2) Keystone Pkwy & E 116th/126th St, Carmel IN (39.9560/-86.1155 & 39.9708/-86.1155; OSM/IndianaMap 2024: diverge/merge **2.1°–5.5°**, teardrop spacing **104–176 m**); 3) I-70 & US 41 Exit 7, Terre Haute IN (39.4310, -87.4125; OSM/IndianaMap 2024: diamond ramps **261–394 m**, merge/diverge **4.3°–9.2°**).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Replace `interchange()` in `tools/make_region.py:2262` with atomic Unit 1 (diamond) / Unit 2 (dogbone) / Unit 4–5 (taper & parallel terminals) builders; attach ramps to outer lane edges; widen ramp look in `ways_look.json` to 4.88 m lane + asymmetric 2.44/1.22 m shoulders with yellow left edge and gore chevrons.
- **Picture**: Not taken yet — staged view `06_ring_ew_east_ic_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `ring-03` — `north_south_x_ring_2` (2 ramps) & `quarry_road_x_ring` (2 ramps) + `lake_road_x_ring` (700 m spacing)
- **Place**: `(365, 1693)` (`north_south_x_ring_2`) & `(1880, 1280)` (`quarry_road_x_ring`) | **Kind**: Incomplete / oversized ring interchanges | **Source**: `tools/make_region.py:2367-2375`
- **What is wrong**: 1) `north_south_x_ring_2` and `quarry_road_x_ring` only built **2 of 4 ramps** (`partial=True` river-proximity fallback), leaving half of all freeway-to-freeway/arterial movements missing with no advance signage. 2) `north_south_x_ring_2` ramp grade reaches **`5.55%`** without acceleration-lane grade upsizing (INDOT Ch. 48 requires upsizing $L_a$ > 3%). 3) `lake_road_x_ring` spaces its ramp termini **`700.0 m` (`2,297 ft`)** apart — nearly **3×** MoDOT's 244 m standard!
- **Reference**: INDOT IDM Ch. 48 (interchange continuity, grade adjustment >3%); MoDOT EPG §234.2 (800 ft termini spacing).
- **Real Midwest examples**: 1) US 31 & E 161st St, Westfield IN (40.0228, -86.1355; OSM/IndianaMap 2024: diverge **2.9°–3.0°**, merge **4.4°**, termini spacing **213.3 m**); 2) Keystone Pkwy & E 116th/126th St, Carmel IN (39.9560/-86.1155 & 39.9708/-86.1155; OSM/IndianaMap 2024: diverge/merge **2.1°–5.5°**, teardrop spacing **104–176 m**); 3) I-70 & US 41 Exit 7, Terre Haute IN (39.4310, -87.4125; OSM/IndianaMap 2024: diamond ramps **261–394 m**, merge/diverge **4.3°–9.2°**).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Upgrade `lake_road_x_ring` to Unit 2 (dogbone, ~180 m spacing), add bridged/viaduct ramps to complete `north_south_x_ring_2` and `quarry_road_x_ring` (or sign explicitly as partial interchanges per MUTCD §2E.30), and grade approaches ≤ 4%.
- **Picture**: Not taken yet — staged view `08_ring_ns_south_half_ic_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `ring-04` — `quarry_line` over `east_west_to_ring_4`, `quarry_line` over `ring_to_east_west_3`, `quarry_line` over `ring`
- **Place**: `3` elevated rail viaduct crossing(s) in `ring` (min clearance `5.80 m`) | **Kind**: Grade-separated rail/metro bridge crossings (`lie=deck`) | **Source**: `mods/base/maps/region.json` (`lines`), `tools/make_region.py:1469` (`quarry_line`)
- **What is wrong**: All `3` `quarry_line` crossings in `ring` are grade-separated viaducts with **`5.80 m`** vertical clearance (PASS vs INDOT `5.03 m` interstate / `4.42 m` road clearance; 0 at-grade rail crossings exist on `base:region`). However, `1` crossing(s) skew as acutely as **`8.8°`** (`quarry_line` over `east_west_to_ring_4` at `(1716, 94)`), creating long dark underpasses without W12-2 vertical clearance signs or pier crash protection (`AASHTO LRFD` / INDOT).
- **Reference**: INDOT IDM Ch. 53 (vertical clearance 16.5 ft interstate / 14.5 ft road, 23 ft over rail); MUTCD 11th Ed. §§2C.27 (W12-2 Low/Vertical Clearance), Part 8 (rail crossings).
- **Real Midwest examples**: 1) CSX / I-70 & US 41 rail overpasses, Terre Haute IN (39.465, -87.410; IndianaMap: signed vertical clearance & pier crash barriers); 2) Norfolk Southern rail viaducts, Battle Creek MI (42.320, -85.182; NAIP); 3) Nickel Plate / Monon bridges, Hamilton County IN.
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Add W12-2 vertical-clearance plaques and concrete pier crash barriers at `quarry_line` viaduct spans over highways/country roads in `core/lines.gd`.

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | `ring` | `motorway` | `motorway` | 6 | 31.0 | 16891.6 | 0.0 | 6.50 | 16.8 | 260.8 | 0 | **WRONG** (white L edge/3.5 m lane) |
| 101 | `ring_to_east_west_1` | `ramp` | `ramp` | 1 | 6.5 | 458.3 | 0.0 | 2.08 | 11.6 | 274.1 | 0 | **BLOCKS** (angle/0 decel) |
| 102 | `ring_to_east_west_2` | `ramp` | `ramp` | 1 | 6.5 | 348.0 | 0.0 | 2.22 | 13.7 | 116.1 | 0 | **BLOCKS** (angle/0 decel) |
| 103 | `east_west_to_ring_1` | `ramp` | `ramp` | 1 | 6.5 | 568.2 | 0.0 | 1.78 | 10.2 | 354.7 | 0 | **BLOCKS** (angle/0 decel) |
| 104 | `east_west_to_ring_2` | `ramp` | `ramp` | 1 | 6.5 | 640.7 | 0.0 | 1.82 | 1.6 | 2026.0 | 0 | **BLOCKS** (angle/0 decel) |
| 105 | `ring_to_east_west_3` | `ramp` | `ramp` | 1 | 6.5 | 395.6 | 0.0 | 2.97 | 13.4 | 258.0 | 0 | **BLOCKS** (angle/0 decel) |
| 106 | `ring_to_east_west_4` | `ramp` | `ramp` | 1 | 6.5 | 442.7 | 0.0 | 3.37 | 4.0 | 896.6 | 0 | **BLOCKS** (angle/0 decel) |
| 107 | `east_west_to_ring_3` | `ramp` | `ramp` | 1 | 6.5 | 277.1 | 0.0 | 4.19 | 14.6 | 89.5 | 0 | **BLOCKS** (angle/0 decel) |
| 108 | `east_west_to_ring_4` | `ramp` | `ramp` | 1 | 6.5 | 331.0 | 0.0 | 3.28 | 12.6 | 215.8 | 0 | **BLOCKS** (angle/0 decel) |
| 109 | `ring_to_lake_road_1` | `ramp` | `ramp` | 1 | 6.5 | 586.5 | 0.0 | 1.09 | 3.3 | 1069.9 | 0 | **BLOCKS** (angle/0 decel) |
| 110 | `ring_to_lake_road_2` | `ramp` | `ramp` | 1 | 6.5 | 584.9 | 0.0 | 1.34 | 5.5 | 646.7 | 0 | **BLOCKS** (angle/0 decel) |
| 111 | `lake_road_to_ring_1` | `ramp` | `ramp` | 1 | 6.5 | 429.0 | 0.0 | 1.84 | 11.2 | 289.4 | 0 | **BLOCKS** (angle/0 decel) |
| 112 | `lake_road_to_ring_2` | `ramp` | `ramp` | 1 | 6.5 | 429.8 | 0.0 | 1.92 | 12.8 | 253.7 | 0 | **BLOCKS** (angle/0 decel) |
| 113 | `ring_to_north_south_1` | `ramp` | `ramp` | 1 | 6.5 | 544.7 | 0.0 | 0.19 | 5.6 | 609.8 | 0 | **BLOCKS** (angle/0 decel) |
| 114 | `ring_to_north_south_2` | `ramp` | `ramp` | 1 | 6.5 | 530.2 | 0.0 | 0.09 | 7.2 | 459.2 | 0 | **BLOCKS** (angle/0 decel) |
| 115 | `north_south_to_ring_1` | `ramp` | `ramp` | 1 | 6.5 | 486.1 | 0.0 | 0.31 | 10.3 | 335.7 | 0 | **BLOCKS** (angle/0 decel) |
| 116 | `north_south_to_ring_2` | `ramp` | `ramp` | 1 | 6.5 | 502.4 | 0.0 | 0.30 | 8.4 | 426.7 | 0 | **BLOCKS** (angle/0 decel) |
| 117 | `ring_to_north_south_3` | `ramp` | `ramp` | 1 | 6.5 | 531.8 | 0.0 | 4.09 | 8.2 | 404.6 | 0 | **BLOCKS** (angle/0 decel) |
| 118 | `north_south_to_ring_3` | `ramp` | `ramp` | 1 | 6.5 | 516.1 | 0.0 | 3.65 | 6.7 | 476.0 | 0 | **BLOCKS** (angle/0 decel) |
| 135 | `old_highway_to_ring_1` | `ramp` | `ramp` | 1 | 6.5 | 404.2 | 0.0 | 1.21 | 12.0 | 298.9 | 0 | **BLOCKS** (angle/0 decel) |
| 136 | `old_highway_to_ring_2` | `ramp` | `ramp` | 1 | 6.5 | 394.0 | 0.0 | 1.01 | 11.0 | 316.0 | 0 | **BLOCKS** (angle/0 decel) |
| 137 | `ring_to_old_highway_1` | `ramp` | `ramp` | 1 | 6.5 | 399.7 | 0.0 | 0.70 | 12.2 | 290.9 | 0 | **BLOCKS** (angle/0 decel) |
| 138 | `ring_to_old_highway_2` | `ramp` | `ramp` | 1 | 6.5 | 388.1 | 0.0 | 0.98 | 11.7 | 291.0 | 0 | **BLOCKS** (angle/0 decel) |
| 139 | `ring_to_quarry_road_1` | `ramp` | `ramp` | 1 | 6.5 | 569.7 | 0.0 | 2.04 | 3.8 | 893.0 | 0 | **BLOCKS** (angle/0 decel) |
| 140 | `quarry_road_to_ring_1` | `ramp` | `ramp` | 1 | 6.5 | 513.6 | 0.0 | 3.07 | 6.9 | 471.1 | 0 | **BLOCKS** (angle/0 decel) |

### Rail/Metro Crossings in This Section
| Line | `lie` | Way Crossed | `(x, z)` | `dy` (way − line, m) | Skew (°) | Verdict |
|---|---|---|---|---:|---:|---|
| `quarry_line` | `deck` | `east_west_to_ring_4` | `(1716, 94)` | -6.40 | 8.8 | PASS clearance (5.80 m); minor signing |
| `quarry_line` | `deck` | `ring` | `(1937, 196)` | -6.40 | 63.4 | PASS clearance (5.80 m); minor signing |
| `quarry_line` | `deck` | `ring_to_east_west_3` | `(1979, 231)` | -7.22 | 75.2 | PASS clearance (6.62 m); minor signing |
| `megacorp_wendwater` | `under` | `ring` | `(-478, -3368)` | 6.00 | 85.5 | PASS (underground tunnel) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `ring` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
