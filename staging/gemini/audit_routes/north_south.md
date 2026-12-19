# Section Route Audit: `north_south` (`road`)

*Zero-sampling route audit of section `north_south` (`tools/map_sections.json`, kind `road`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `25` (`31.25 km` total; `0.62 km` elevated deck)
- **Listed squares / Grid street edges**: `0` squares / `0` grid street edges
- **District looks present**: None (open country / road section)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `3`
- **`tools/check_section.py north_south --quick`**: exit `0` — `SECTION north_south: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `38`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `0`

## 2. Day Pictures (Staged in `views.json` — Pending Clear Machine per Rule 7)

> *Not yet captured: external `wt_sweep` headless Godot processes were running continuously on this machine during this session. Per Rule 7, windowed `tools/shots.gd` was not launched and no external Godot process was stopped. All views below are staged in [`views.json`](views.json) (midday `hour=11.5`, Mac Metal renderer).*

- Staged view `09_ns_ew_system_ic_aerial` (`views.json`): North-South × East-West downtown system interchange aerial: 17° ramps, 509–542 m lengths (Metal)

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `north_south-01` | `north_south` | All along `north_south` (20.69 km) | `wrong` | `measured` | 1) **White left/inner edge line** (`ways_look |
| `north_south-02` | 24 interchange ramps on `north_south` | All 24 ramps owned by `north_south` | `blocks` | `measured` | 1) **Divergence/merge angles = `10 |
| `north_south-03` | `east_side_to_north_south_1, north_south_to_east_side_1, north_south_to_plat_1, north_south_to_row_-3_1_1, north_south_to_row_-3_1_2, north_south_to_row_-5_1_1` (+14 more) | Worst at `(648, -8338)` (`38` gaps across `20` ramps) | `blocks` | `measured` | Engine check `tools/ramp_ends |

### `north_south-01` — `north_south`
- **Place**: All along `north_south` (20.69 km) | **Kind**: Motorway (`kind=motorway`, 6 lanes, `speed=31 m/s` / 69.3 mph) | **Source**: `mods/base/ways/ways_look.json:4-27`, `core/ways.gd:54`, `mods/base/maps/region.json` (`ways[1]`)
- **What is wrong**: 1) **White left/inner edge line** (`ways_look.json:12`, `#e8e6df`) on a divided motorway — MUTCD mandates **SOLID YELLOW** left edge line. 2) Lane width `3.50 m` (`11.5 ft`, `core/ways.gd:54`) is below INDOT freeway standard **`3.66 m` (`12.0 ft`)**. 3) Zero overhead interchange EXIT guide signs (`MUTCD Part 2E`). 4) Max vertex bend `0.2°` (`0` bends >20°), min curve radius `12266.1 m`, max grade `3.2%`.
- **Reference**: MUTCD 11th Ed. §§3B.09 (yellow left edge line on divided highways), 2E (freeway exit guide signs) (https://mutcd.fhwa.dot.gov/); INDOT IDM Ch. 53 (12 ft freeway lanes, ≤4% grade).
- **Real Midwest examples**: 1) US 31 & E 161st St, Westfield IN (40.0228, -86.1355; OSM/IndianaMap 2024: diverge **2.9°–3.0°**, merge **4.4°**, termini spacing **213.3 m**); 2) Keystone Pkwy & E 116th/126th St, Carmel IN (39.9560/-86.1155 & 39.9708/-86.1155; OSM/IndianaMap 2024: diverge/merge **2.1°–5.5°**, teardrop spacing **104–176 m**); 3) I-70 & US 41 Exit 7, Terre Haute IN (39.4310, -87.4125; OSM/IndianaMap 2024: diamond ramps **261–394 m**, merge/diverge **4.3°–9.2°**).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Change `motorway.paint` inner line color in `mods/base/ways/ways_look.json:12` from `#e8e6df` to MUTCD yellow `#f2c12e`; support `lane_width: 3.66` per kind in `core/ways.gd`; add Part 2E overhead guide sign gantries upstream of every exit on `north_south`.
- **Picture**: Not taken yet — staged view `09_ns_ew_system_ic_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `north_south-02` — 24 interchange ramps on `north_south`
- **Place**: All 24 ramps owned by `north_south` | **Kind**: Interchange ramps (`kind=ramp`) | **Source**: `tools/make_region.py:568, 2262-2405`, `mods/base/ways/ways_look.json:29-49, 545`
- **What is wrong**: 1) **Divergence/merge angles = `10.7°–18.5°`** (5× to 11× sharper than INDOT IDM Ch. 48 standard **`2°17′26″` / 2–5°**). 2) Every ramp branches from the motorway **centerline** with **0 m** deceleration/acceleration lane (INDOT Fig. 48-4 requires **168–187 m** decel & **433–494 m** accel at 70 mph). 3) Extreme ramp lengths **`225–542 m`** driven by oversized 480–700 m diamond termini spacing (vs MoDOT **244 m / 800 ft**). 4) Narrow single-lane width **`3.5 m`** (`6.5 m` paved total) vs INDOT **`4.88 m` (16 ft)** lane + `2.44 m` R / `1.22 m` L shoulders (`8.53 m` total). 5) **White paint on BOTH edges** (`ways_look.json:35`, missing **YELLOW** left edge line per MUTCD §3B.09) and **0 gore chevron markings** (`§3B.05`). 6) Max grade `4.65%` on `east_west_to_north_south_1`; sharpest radius `98.9 m` on `plat_to_north_south_1`.
- **Reference**: INDOT IDM Ch. 48 (§48-4: 2°17′26″ diverge, 50:1 merge, Fig. 48-4 accel/decel lengths, 16 ft ramp lane + 8/4 ft shoulders); MoDOT EPG §234.2 (800 ft diamond spacing); TxDOT RDM §15.7.7; MUTCD 11th Ed. §§3B.05, 3B.07, 3B.09.
- **Real Midwest examples**: 1) US 31 & E 161st St, Westfield IN (40.0228, -86.1355; OSM/IndianaMap 2024: diverge **2.9°–3.0°**, merge **4.4°**, termini spacing **213.3 m**); 2) Keystone Pkwy & E 116th/126th St, Carmel IN (39.9560/-86.1155 & 39.9708/-86.1155; OSM/IndianaMap 2024: diverge/merge **2.1°–5.5°**, teardrop spacing **104–176 m**); 3) I-70 & US 41 Exit 7, Terre Haute IN (39.4310, -87.4125; OSM/IndianaMap 2024: diamond ramps **261–394 m**, merge/diverge **4.3°–9.2°**).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Replace `interchange()` in `tools/make_region.py:2262` with atomic Unit 1 (diamond) / Unit 2 (dogbone) / Unit 4–5 (taper & parallel terminals) builders; attach ramps to outer lane edges; widen ramp look in `ways_look.json` to 4.88 m lane + asymmetric 2.44/1.22 m shoulders with yellow left edge and gore chevrons.
- **Picture**: Not taken yet — staged view `09_ns_ew_system_ic_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `north_south-03` — `east_side_to_north_south_1, north_south_to_east_side_1, north_south_to_plat_1, north_south_to_row_-3_1_1, north_south_to_row_-3_1_2, north_south_to_row_-5_1_1` (+14 more)
- **Place**: Worst at `(648, -8338)` (`38` gaps across `20` ramps) | **Kind**: Ramp-to-road junction surfaces (`tools/ramp_ends.gd`) | **Source**: `tools/ramp_ends.gd`, `core/ways.gd`, `tools/make_region.py:2262`
- **What is wrong**: Engine check `tools/ramp_ends.tscn` (`RAMPENDS: FAIL`) measured **`38` unpaved/dark surface gaps** across `20` ramps in `north_south` (including `2` bare-grass runs where cars drive off pavement; longest gap **`26.9 m`** on `north_south_to_row_-5_1_2` from `(648.0, -8338.2)` to `(640.4, -8312.4)`). Caused by acute centerline ramp joins producing clipped junction mouths (`mouth` 58–99 m > `reach` 37–65 m) and ungraded terrain.
- **Reference**: INDOT IDM Ch. 48 (continuous paved gore & graded embankment under ramp terminals); `tools/ramp_ends.gd` (0 gaps required).
- **Real Midwest examples**: 1) US 31 & E 161st St, Westfield IN (40.0228, -86.1355; OSM/IndianaMap 2024: diverge **2.9°–3.0°**, merge **4.4°**, termini spacing **213.3 m**); 2) Keystone Pkwy & E 116th/126th St, Carmel IN (39.9560/-86.1155 & 39.9708/-86.1155; OSM/IndianaMap 2024: diverge/merge **2.1°–5.5°**, teardrop spacing **104–176 m**); 3) I-70 & US 41 Exit 7, Terre Haute IN (39.4310, -87.4125; OSM/IndianaMap 2024: diamond ramps **261–394 m**, merge/diverge **4.3°–9.2°**).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Rebuilding ramps to Unit 1/2/4/5 (outer-edge 2.3°/50:1 terminals + earthwork grading prism under every interchange) eliminates all clipped junction mouths and bare-earth gaps.
- **Picture**: Not taken yet — staged view `09_ns_ew_system_ic_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

## 4. Verbatim Engine Faults Placed in This Section

### `tools/ramp_ends.tscn` (`38` gaps)
```text
RAMPENDS gap row_-3_1_to_north_south_1 from (780.8, -4852.5) to (762.8, -4858.4), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_-3_1_to_north_south_1 from (578.0, -5112.4) to (572.1, -5138.1), 26.4 m: dark middle, dark left edge, dark right edge
RAMPENDS gap row_-3_1_to_north_south_2 from (316.0, -4847.5) to (333.9, -4841.6), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_-3_1_to_north_south_2 from (518.7, -4587.6) to (524.7, -4561.9), 26.4 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_row_-3_1_1 from (553.1, -4562.4) to (560.5, -4587.7), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_-3_1_1 from (762.4, -4841.6) to (780.8, -4847.6), 19.4 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_row_-3_1_2 from (543.7, -5137.6) to (536.3, -5112.3), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_-3_1_2 from (334.4, -4858.4) to (316.0, -4852.4), 19.4 m: dark middle, dark left edge, dark right edge
RAMPENDS gap row_-5_1_to_north_south_1 from (885.6, -8052.5) to (867.6, -8058.4), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_-5_1_to_north_south_1 from (682.3, -8312.3) to (676.2, -8338.1), 26.5 m: dark middle, dark left edge, dark right edge
RAMPENDS gap row_-5_1_to_north_south_2 from (420.8, -8047.5) to (438.8, -8041.6), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_-5_1_to_north_south_2 from (624.0, -7787.7) to (630.0, -7761.9), 26.5 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_row_-5_1_1 from (658.4, -7762.3) to (665.8, -7787.6), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_-5_1_1 from (867.2, -8041.6) to (885.6, -8047.6), 19.4 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_row_-5_1_2 from (648.0, -8338.2) to (640.4, -8312.4), 26.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_-5_1_2 from (439.2, -8058.4) to (420.8, -8052.4), 19.4 m: dark middle, dark left edge, dark right edge
RAMPENDS gap row_3_1_to_north_south_1 from (559.7, 4747.5) to (541.7, 4741.6), 19.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_3_1_to_north_south_1 from (349.8, 4487.6) to (343.1, 4462.0), 26.5 m: dark middle, dark left edge, dark right edge
RAMPENDS gap row_3_1_to_north_south_2 from (94.9, 4752.5) to (112.9, 4758.4), 19.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_3_1_to_north_south_2 from (305.2, 5012.2) to (312.0, 5038.1), 26.8 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_row_3_1_1 from (340.3, 5038.0) to (347.1, 5012.6), 26.3 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_3_1_1 from (541.8, 4758.3) to (559.7, 4752.5), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_row_3_1_2 from (314.8, 4462.0) to (308.0, 4487.4), 26.3 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_3_1_2 from (112.8, 4741.7) to (94.9, 4747.5), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap row_5_2_to_north_south_1 from (574.1, 7947.5) to (556.1, 7941.7), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_5_2_to_north_south_1 from (359.0, 7687.6) to (352.0, 7662.0), 26.5 m: dark middle, dark left edge, dark right edge
RAMPENDS gap row_5_2_to_north_south_2 from (109.3, 7952.5) to (127.3, 7958.3), 19.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_5_2_to_north_south_2 from (324.9, 8212.2) to (332.1, 8238.0), 26.8 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_row_5_2_1 from (360.4, 8238.1) to (366.8, 8212.0), 26.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_5_2_1 from (556.2, 7958.4) to (574.2, 7952.5), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_row_5_2_2 from (323.7, 7661.9) to (317.1, 7688.0), 26.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_5_2_2 from (127.2, 7941.6) to (109.3, 7947.5), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_plat_1 from (262.2, -851.1) to (250.0, -850.0), 12.3 m: dark middle, dark left edge, dark right edge
RAMPENDS gap plat_to_north_south_1 from (250.0, -750.0) to (261.9, -750.0), 11.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap north_south_to_east_side_1 from (425.2, -333.4) to (442.2, -353.4), 26.4 m: bare right edge, bare middle, dark left edge, bare left edge
RAMPENDS gap north_south_to_east_side_1 from (562.0, -440.5) to (567.1, -446.6), 8.0 m: dark middle, dark left edge, dark right edge
RAMPENDS gap east_side_to_north_south_1 from (567.6, -453.1) to (562.5, -459.8), 8.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_side_to_north_south_1 from (443.1, -605.0) to (432.8, -626.5), 23.8 m: bare middle, bare left edge, bare right edge, dark left edge, dark middle, dark right edge
```

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `north_south` | `motorway` | `motorway` | 6 | 31.0 | 20689.6 | 625.0 | 3.20 | 0.2 | 12266.1 | 0 | **WRONG** (white L edge/3.5 m lane) |
| 97 | `north_south_to_east_west_1` | `ramp` | `ramp` | 1 | 6.5 | 541.7 | 0.0 | 3.75 | 14.1 | 442.0 | 0 | **BLOCKS** (angle/0 decel) |
| 98 | `north_south_to_east_west_2` | `ramp` | `ramp` | 1 | 6.5 | 541.8 | 0.0 | 3.16 | 14.0 | 443.1 | 0 | **BLOCKS** (angle/0 decel) |
| 99 | `east_west_to_north_south_1` | `ramp` | `ramp` | 1 | 6.5 | 509.1 | 0.0 | 4.65 | 13.2 | 370.0 | 0 | **BLOCKS** (angle/0 decel) |
| 100 | `east_west_to_north_south_2` | `ramp` | `ramp` | 1 | 6.5 | 509.3 | 0.0 | 4.17 | 13.1 | 371.6 | 0 | **BLOCKS** (angle/0 decel) |
| 119 | `row_-3_1_to_north_south_1` | `ramp` | `ramp` | 1 | 6.5 | 446.6 | 0.0 | 0.79 | 14.3 | 224.0 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 120 | `row_-3_1_to_north_south_2` | `ramp` | `ramp` | 1 | 6.5 | 446.6 | 0.0 | 0.57 | 14.3 | 223.3 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 121 | `north_south_to_row_-3_1_1` | `ramp` | `ramp` | 1 | 6.5 | 457.7 | 0.0 | 0.83 | 13.5 | 242.6 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 122 | `north_south_to_row_-3_1_2` | `ramp` | `ramp` | 1 | 6.5 | 457.7 | 0.0 | 0.82 | 13.6 | 241.3 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 123 | `row_-5_1_to_north_south_1` | `ramp` | `ramp` | 1 | 6.5 | 447.0 | 0.0 | 1.75 | 14.3 | 223.6 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 124 | `row_-5_1_to_north_south_2` | `ramp` | `ramp` | 1 | 6.5 | 446.9 | 0.0 | 1.71 | 14.3 | 224.6 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 125 | `north_south_to_row_-5_1_1` | `ramp` | `ramp` | 1 | 6.5 | 457.4 | 0.0 | 2.04 | 13.6 | 242.0 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 126 | `north_south_to_row_-5_1_2` | `ramp` | `ramp` | 1 | 6.5 | 457.3 | 0.0 | 1.99 | 13.3 | 245.5 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 127 | `row_3_1_to_north_south_1` | `ramp` | `ramp` | 1 | 6.5 | 451.3 | 0.0 | 0.38 | 14.0 | 230.9 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 128 | `row_3_1_to_north_south_2` | `ramp` | `ramp` | 1 | 6.5 | 451.6 | 0.0 | 0.58 | 14.0 | 231.5 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 129 | `north_south_to_row_3_1_1` | `ramp` | `ramp` | 1 | 6.5 | 452.9 | 0.0 | 0.58 | 13.8 | 235.2 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 130 | `north_south_to_row_3_1_2` | `ramp` | `ramp` | 1 | 6.5 | 453.2 | 0.0 | 0.38 | 13.8 | 235.9 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 131 | `row_5_2_to_north_south_1` | `ramp` | `ramp` | 1 | 6.5 | 454.5 | 0.0 | 0.84 | 13.7 | 238.0 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 132 | `row_5_2_to_north_south_2` | `ramp` | `ramp` | 1 | 6.5 | 454.9 | 0.0 | 0.92 | 13.6 | 239.4 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 133 | `north_south_to_row_5_2_1` | `ramp` | `ramp` | 1 | 6.5 | 449.6 | 0.0 | 0.57 | 14.2 | 227.5 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 134 | `north_south_to_row_5_2_2` | `ramp` | `ramp` | 1 | 6.5 | 450.0 | 0.0 | 0.61 | 14.1 | 228.8 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 141 | `north_south_to_plat_1` | `ramp` | `ramp` | 1 | 6.5 | 434.9 | 0.0 | 0.00 | 14.5 | 114.6 | 1 | **BLOCKS** (angle/0 decel/1 gaps) |
| 142 | `plat_to_north_south_1` | `ramp` | `ramp` | 1 | 6.5 | 298.3 | 0.0 | 0.00 | 13.5 | 98.9 | 1 | **BLOCKS** (angle/0 decel/1 gaps) |
| 144 | `north_south_to_east_side_1` | `ramp` | `ramp` | 1 | 6.5 | 224.6 | 0.0 | 0.09 | 13.9 | 102.8 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 145 | `east_side_to_north_south_1` | `ramp` | `ramp` | 1 | 6.5 | 270.1 | 0.0 | 0.00 | 10.4 | 211.9 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |

### Rail/Metro Crossings in This Section
| Line | `lie` | Way Crossed | `(x, z)` | `dy` (way − line, m) | Skew (°) | Verdict |
|---|---|---|---|---:|---:|---|
| `ditch_line` | `under` | `north_south_to_east_west_2` | `(348, -40)` | 6.91 | 59.8 | PASS (underground tunnel) |
| `ditch_line` | `under` | `north_south` | `(403, -40)` | 6.90 | 88.5 | PASS (underground tunnel) |
| `ditch_line` | `under` | `east_west_to_north_south_1` | `(462, -40)` | 6.90 | 63.3 | PASS (underground tunnel) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `north_south` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
