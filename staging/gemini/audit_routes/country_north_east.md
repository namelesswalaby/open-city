# Section Route Audit: `country_north_east` (`country`)

*Zero-sampling route audit of section `country_north_east` (`tools/map_sections.json`, kind `country`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `24` (`72.24 km` total; `1.53 km` elevated deck)
- **Listed squares / Grid street edges**: `44` squares / `60` grid street edges
- **District looks present**: `(default)` (44)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `2` | **Rail crossings**: `0`
- **`tools/check_section.py country_north_east --quick`**: exit `0` — `SECTION country_north_east: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `2`

## 2. Day Pictures (Staged in `views.json` — Pending Clear Machine per Rule 7)

> *Not yet captured: external `wt_sweep` headless Godot processes were running continuously on this machine during this session. Per Rule 7, windowed `tools/shots.gd` was not launched and no external Godot process was stopped. All views below are staged in [`views.json`](views.json) (midday `hour=11.5`, Mac Metal renderer).*

- Staged view `03_east_end_rb_north_aerial` (`views.json`): `roundabout_east_end_north` aerial: 16-sided 4.1 m ring, no truck apron/splitter islands (Metal)
- Staged view `04_east_end_rb_south_driver` (`views.json`): `roundabout_east_end_south` driver's eye: no yield line, no curb/apron, ungraded edge (Metal)
- Staged view `19_damhead_promenade_apron_walker` (`views.json`): Damhead Promenade walker's eye: 30% sloped stone driveway aprons crossing sidewalk (Metal)
- Staged view `23_country_white_centerline_driver` (`views.json`): Country mile road driver's eye: non-MUTCD white centerline & 0.3 m shoulder (Metal)
- Staged view `24_north_arrivals_aerial` (`views.json`): North Arrivals complex aerial: 5.25 m loop, 18-bay lot, 2.0 m path (Metal)

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `country_north_east-01` | `roundabout_east_end_north` & `roundabout_east_end_south` | `(9550, -436.9)` & `(9550, -306.9)` — East End *(was `-612`/`-132`)* | `blocks` *(partly fixed in `#660`)* | `measured` | **Re-audited at `a71a1577b` (`#660`):** **Fixed**: `130.0 m` dogbone spacing (was `480.0 m`), flat raised shelves (`16.4/16.5 m`), ICD `39.1 m`. **Still open**: `4.10 m` circ width, `0.0 m` truck apron, 16-gon (`22.5°` bends / `< BEND_SHORT`), 0 splitter/yield/lamps, `WAYS_LOOK` `corner_radius 6.0` FAULT, landing edge-line jog (`#733`) |
| `country_north_east-02` | 21 country roads (`row_-5_1`, `row_-4_3`, `row_-3_2`, `row_-2_2`, `row_-1_2`, `col_1_1` (+15 more)) | All 21 country roads owned by `country_north_east` | `wrong` | `measured` | 1) **WHITE dashed centerline (`#dedad0`, `ways_look |
| `country_north_east-03` | `north_arrivals` | All 1 avenues/main streets owned by `country_north_east` | `wrong` | `measured` | 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0 |
| `country_north_east-04` | `2` multi-arm / acute-angle junctions (`JSHAPE R2 fault`) | `2` junction(s) in `country_north_east` (e.g., `(4050, -3250)`) | `wrong` | `measured` | Headless Godot `jshape` flagged **`2` R2 junction faults** in `country_north_east` where arms meet at `<50°` or ≥5 arms  |
| `country_north_east-05` | `country_north_east` street grid (`(default)` (44 sq)) | All `44` listed squares / `60` grid street edges in `country_north_east` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `60` street edges (`PROWAG §§R304, R305`); shader-d |
| `country_north_east-06` | `damhead_rowing_bank` switchback + `damhead_promenade` 30% aprons + `branches_lake_ramp` earthwork FAIL | `(6520, -5474..-5455)` — Damhead Rowing Bank | `blocks` | `measured` | 1) `damhead_rowing_bank` switchback (`3 |
| `country_north_east-07` | `mods/base/ways/north_station.gd` road loop, exit drive, 18-bay lot, crosswalk & 420 m path | `(744..981, -10450..-9650)` — North Arrivals / Port Accord | `wrong` | `measured` | 1) `tools/check_earth |

### `country_north_east-01` — `roundabout_east_end_north` & `roundabout_east_end_south`
- **Place**: `(9550, -436.9)` & `(9550, -306.9)` — East End *(moved from `-612`/`-132` in Windows 596 `#660`)* | **Kind**: Single-lane roundabouts (`look=roundabout`) | **Source**: `tools/make_region.py`, `mods/base/ways/ways_look.json:544`, `core/ways.gd:175`, `tools/check_ways_look.py`, `staging/gemini/checks/check_roundabouts.py`
- **What is wrong (Original baseline at `7f0d9e065`)**: 1) **Circulatory paved width = `4.1 m` (`13.5 ft`)** (`3.5 m` lane + `0.3 m` ragged shoulders, **0 m truck apron**) vs NCHRP 1043 **`4.3–6.1 m` (14–20 ft) circulatory lane + `3.0 m` (10 ft) mountable concrete truck apron** — WB-67 trucks drop off into ungraded grass! 2) **16-sided polygon** (`6.8 m` chords, **`22.7°` vertex bends** > `core/ways.gd` `SHARPEST=20°`), AND `6.8 m < BEND_SHORT (40.0 m)` prevents `core/ways.gd` from drawing junction surfaces/corners at all 4 arms! 3) **0 splitter islands, 0 curbs, 0 MUTCD Ch. 3D yield lines ('shark's teeth'), 0 pedestrian refuges, 0 lighting**, ungraded natural slope (`0.05–0.09 m`). 4) Fails `tools/check_ways_look.py` (`FAULT roundabout: corner_radius 6.0, J7 allows 0 or 4.5`). 5) Spaced **480.0 m** apart instead of 150–185 m Indiana dogbone spacing.
- **Post-`#660` Re-Audit (`a71a1577b`, Windows 596 — measured vs Units 2 & 3)**:
  - **Fixed (`#660`):** (1) **Dogbone spacing** pulled in from **`480.0 m`** to **`130.0 m`** center-to-center (`(9550, -436.9)` to `(9550, -306.9)`), inside Unit 2 / Carmel Keystone Pkwy benchmark (`104–176 m`) and **PASSES** `check_roundabouts.py` pair check (`<= 200 m`); (2) **Level raised shelves** (`east_end_north` at `16.4 m`, `east_end_south` at `16.5 m`, matching `col_6_2_bridge` height with `20 m` non-deck approach on each shelf; all 4 earthworks pass `check_earth.py`, eliminating the old `0.15–0.31%` ungraded natural tilt); (3) **ICD = `39.1 m`** (`R_center = 17.5 m`, `circ = 4.10 m`), inside NCHRP 1043 single-lane range (`32.0–45.7 m`, Unit 2/3 target `40.0 m`).
  - **Still open (caught live by `check_roundabouts.py` & `check_ways_look.py` on `a40619f61`):** (1) **Circulatory paved width** remains **`4.10 m`** (`3.50 m` lane + `2 × 0.30 m` ragged shoulders) vs Unit 3 / NCHRP 1043 §6.5.2 **`4.9–6.1 m` (target `5.5 m`)**; (2) **Truck apron** remains **`0.0 m`** vs Unit 3 **`>= 2.4 m` (target `3.0 m`)**; (3) **16-sided polygon** (`102.58 m` perimeter, `6.4 m` chords, **`22.5°` bends** > `SHARPEST = 20°` and `< BEND_SHORT = 40.0 m`) vs Unit 2/3 **`>= 24` (target `32–36`) vertices** — still suppresses junction ground drawing and causes the edge-line jog at each ring's landing (`#733`); (4) **0 splitter islands, 0 MUTCD §3D.02 yield triangles (shark's teeth), 0 R1-2 / R6-4 signs, 0 lighting** (`ways_look.json:544` `lamps: []`); (5) **Still fails `tools/check_ways_look.py`**: `FAULT roundabout: corner_radius 6.0, J7 allows 0 or 4.5`.
- **Reference**: NCHRP Research Report 1043 *Guide for Roundabouts* (https://www.nationalacademies.org/publications/27069); MUTCD 11th Ed. Ch. 3D (§§3D.01–3D.07); `tools/check_ways_look.py`; `staging/gemini/checks/check_roundabouts.py`.
- **Real Midwest examples**: 1) E 126th St & Keystone Service Roundabout, Carmel IN (39.9711, -86.1184; OSM/IndianaMap 2024: ICD **33.9 m**, 1 lane + truck apron + splitter islands); 2) Rangeline Rd & E 126th St W Roundabout, Carmel IN (39.9707, -86.1286; OSM/IndianaMap 2024: ICD **34.8 m**); 3) SR 32 & Hendricks Dr (I-65 Exit 140), Lebanon IN (40.0343, -86.4532; OSM/IndianaMap 2024: ICD **39.0 m**, 1 lane).
- **Severity**: `blocks` | **Certainty**: `measured` | **Status at `a71a1577b`:** **PARTLY FIXED** (spacing & level shelves fixed; ring cross-section, tessellation, markings, lighting & `WAYS_LOOK` still open)
- **Fix**: Keep `#660`'s `130.0 m` spacing and `16.4/16.5 m` shelves; upgrade `roundabout` look & ring tessellation to Unit 3 (≥24–36 verts, `5.5 m` circulatory width + `3.0 m` mountable truck apron, raised splitter islands, MUTCD §3D.02 shark's-tooth yield lines, lighting, fix `corner_radius` J7 fault, and resolve landing edge-line jog in `#733`).
- **Picture**: PC D3D12 pictures landed in `pictures/item660/` (`05_rings_from_bridge.png`, `08_overhead.png`, `09_north_ring_above.png`, `10_south_ring_above.png`); Sherry Metal views `03–04` remain staged in [`views.json`](views.json) (update camera targets from `-612`/`-132` to `-436.9`/`-306.9` when Sherry is idle).

### `country_north_east-02` — 21 country roads (`row_-5_1`, `row_-4_3`, `row_-3_2`, `row_-2_2`, `row_-1_2`, `col_1_1` (+15 more))
- **Place**: All 21 country roads owned by `country_north_east` | **Kind**: Rural two-way roads (`kind=country`) | **Source**: `mods/base/ways/ways_look.json:154-173`, `tools/make_region.py`
- **What is wrong**: 1) **WHITE dashed centerline (`#dedad0`, `ways_look.json:162`) on two-way rural highways** — violates MUTCD 11th Ed. §3B.01 which strictly mandates **YELLOW** centerlines separating opposing directions (white dashes mean same-direction traffic!). 2) Paved shoulder **`0.30 m` (`1.0 ft`)** (`ways_look.json:158`) is far below INDOT IDM Ch. 53 minimum **`0.61 m` (2 ft)** / desirable **`1.22–2.44 m` (4–8 ft)**. 3) Edge lines `0.10 m` (4 in) vs MUTCD 11th Ed. 6 in (`0.15 m`) safety standard; missing R1-1 STOP / W3-1 Stop Ahead signs at rural crossroads. Furthermore, `2` country way(s) exceed 8% grade (worst: `branches_lake_ramp` at **`9.02%`** near `[6764.1, -5397.1]`).
- **Reference**: MUTCD 11th Ed. §§3B.01 (yellow two-way centerline), 3B.09 (6-in white edge lines), 2B.04 (R1-1 STOP); INDOT IDM Ch. 53/55 (rural collector/local 10–12 ft lanes, 2–8 ft shoulders).
- **Real Midwest examples**: 1) Hamilton County rural mile roads (E 161st / 191st St east of Westfield IN, 40.023, -86.080; IndianaMap 2024: double/dashed **yellow** centerline, 4–6 ft shoulders, 35–50 ft corner radii); 2) Boone County SR 32 / CR 400E near Lebanon IN (40.038, -86.420; IndianaMap: yellow centerline, solid white edge lines, R1-1 STOP + W3-1); 3) Vigo County rural roads east of Terre Haute IN (39.434, -87.280; IndianaMap: yellow centerline, paved/gravel 4 ft shoulders).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `country` look in `mods/base/ways/ways_look.json:154-173` to Unit 8: change centerline color to MUTCD yellow `#f2c12e` (`dash: [3.05, 9.14]`), widen `shoulder` from `0.3` to `1.22 m` (4 ft), widen edge line to `0.15 m`, and place R1-1/W3-1 signs at every country crossroads.
- **Picture**: Not taken yet — staged view `23_country_white_centerline_driver` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `country_north_east-03` — `north_arrivals`
- **Place**: All 1 avenues/main streets owned by `country_north_east` | **Kind**: Urban arterials / main streets (`avenue`, `main_street`) | **Source**: `mods/base/ways/ways_look.json:51-152, 517-543`, `core/junctions.gd:128, 154`
- **What is wrong**: 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0.15–0.18 m` curbs (`PROWAG §§R304, R305`). 2) Crosswalk stripes `0.70 m` (> 0.61 m MUTCD §3C.03 max), stop-bar setback `1.0 m` (< 1.22 m MUTCD §3B.19 min), and UK-style broken `give_way` lines instead of US shark's teeth. 3) **0 bike lanes** (`MUTCD Part 9`). 4) `avenue_suburb` (0 ways) sets `corner_radius: 0`, and `boulevard`/`ditch_walk` (0) uses a **white** inner median edge line (`ways_look.json:527`) instead of **yellow** (`MUTCD §3B.09`). 5) Traffic signals use fixed `3.0 s` amber (`region.json:traffic_lights`), short for `16 m/s` (36 mph) avenues (ITE formula requires `3.6–4.0 s`).
- **Reference**: MUTCD 11th Ed. §§3B.09, 3B.19, 3C.03, Part 4, Part 9; US Access Board PROWAG §§R302, R304, R305.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `avenue`, `avenue_suburb`, `main_street`, and `boulevard` in `ways_look.json` and `core/ways.gd` to Unit 7 & Unit 9 (curb ramps + DWS, 0.50 m continental stripes, 1.3 m stop-bar setback, yellow median inner edge, rounded corners, optional 1.5–1.8 m bike lanes).
- **Picture**: Not taken yet — staged view `03_east_end_rb_north_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `country_north_east-04` — `2` multi-arm / acute-angle junctions (`JSHAPE R2 fault`)
- **Place**: `2` junction(s) in `country_north_east` (e.g., `(4050, -3250)`) | **Kind**: Urban/rural multi-arm or acute (<50°) intersections | **Source**: `tools/junction_shape.gd`, `core/junctions.gd`, `tools/make_region.py`
- **What is wrong**: Headless Godot `jshape` flagged **`2` R2 junction faults** in `country_north_east` where arms meet at `<50°` or ≥5 arms without a roundabout, pushing crosswalks up to `17.6 m` from the intersection center. First example: `(4050.0, -3250.0)` — 4 arms (country 0 deg, country 147 deg, country 180 deg, country 328 deg), sharpest corner 32 deg, crossings up to 13.2 m out; not a roundabout, with a corner of 32 deg.
- **Reference**: INDOT IDM Ch. 46 (intersection skew ≥ 75° preferred, 60° min; avoid 5+ leg intersections without roundabout); NCHRP Report 1043; `tools/check_section.py` R2.
- **Real Midwest examples**: 1) E 126th St & Keystone Service Roundabout, Carmel IN (39.9711, -86.1184; OSM/IndianaMap 2024: ICD **33.9 m**, 1 lane + truck apron + splitter islands); 2) Rangeline Rd & E 126th St W Roundabout, Carmel IN (39.9707, -86.1286; OSM/IndianaMap 2024: ICD **34.8 m**); 3) SR 32 & Hendricks Dr (I-65 Exit 140), Lebanon IN (40.0343, -86.4532; OSM/IndianaMap 2024: ICD **39.0 m**, 1 lane). Also Carmel Rangeline Rd & Main St (5-leg converted to modern roundabout).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Convert 5-arm rural/arterial hubs (e.g., Damhead `(7950,-4850)`) to Unit 3 roundabouts; realign acute diagonal avenue/street crossings or restrict minor-leg turns and install channelized median islands.

### `country_north_east-05` — `country_north_east` street grid (`(default)` (44 sq))
- **Place**: All `44` listed squares / `60` grid street edges in `country_north_east` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `60` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

### `country_north_east-06` — `damhead_rowing_bank` switchback + `damhead_promenade` 30% aprons + `branches_lake_ramp` earthwork FAIL
- **Place**: `(6520, -5474..-5455)` — Damhead Rowing Bank | **Kind**: Lakeside switchback, promenade driveways & earthworks | **Source**: `tools/make_region.py:212`, `mods/base/blocks/damhead_promenade.tscn:60-208`, `tools/check_earth.py`
- **What is wrong**: 1) `damhead_rowing_bank` switchback (`3.0 m × 66.5 m`, `8.3%` grade, `3.45 m` rise) lacks PROWAG §R407 intermediate level rest landings (required every 0.76 m rise) and §R409 handrails. 2) `damhead_promenade.tscn` pitches 5 commercial driveway aprons at **`30.0%`** across the sidewalk (see `blocks-01`). 3) `tools/check_earth.py` FAILS on `branches_e1` (`branches_lake_ramp` 13.4 m from earthwork vs 60 m rule E2) and `branches_lake_ramp` (4.1 m open-land step, rule E3). 4) `WALKNET: FAIL` isolates Damhead (`2` blocks) 6,549.3 m from every other walking group.
- **Reference**: PROWAG 36 CFR 1190 §§R302.5, R407.6–7, R409; INDOT Driveway Manual (≤8% commercial apron); `tools/check_earth.py` E2/E3.
- **Real Midwest examples**: 1) Geist Reservoir / Carmel waterfront walks & ramps, IN; 2) Indianapolis White River State Park bank switchbacks (39.767, -86.170; IndianaMap); 3) Battle Creek Linear Park riverfront.
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Add 4 level rest landings + handrails to `rowing_switchback()`, rebuild `damhead_promenade` aprons to Unit 10 (≤8% apron, ≤2% walk cross slope), fix `branches_lake_ramp` E2/E3 earthwork clearances, and link Damhead & The Branches to `walk_net.gd`.
- **Picture**: Not taken yet — staged view `19_damhead_promenade_apron_walker` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `country_north_east-07` — `mods/base/ways/north_station.gd` road loop, exit drive, 18-bay lot, crosswalk & 420 m path
- **Place**: `(744..981, -10450..-9650)` — North Arrivals / Port Accord | **Kind**: Custom scripted terminal road & pedestrian complex | **Source**: `mods/base/ways/north_station.gd:230-437`, `tools/check_earth.py` (`north_arrivals` E2 FAIL)
- **What is wrong**: 1) `tools/check_earth.py` FAILS E2 on `north_arrivals` (`north_arrivals` way lies `0.0 m` from earthwork line vs 60 m rule — missing from `earthworks[7].ways`). 2) One-way pickup `loop` is `5.25 m` wide (tight for passing a stopped pickup car; standard curb-side pickup lane + bypass = `6.7–7.3 m` / 22–24 ft). 3) 18-space parking gallery (`4.0 m` pitch) has **0 ADA accessible stalls**. 4) 420 m connector `path` to The Plat is `2.0 m` wide (narrow for shared-use path) with no lighting, and the `2.68 m` crosswalk lacks curb ramps, DWS, and W11-2 sign.
- **Reference**: PROWAG §§R304, R305; 2010 ADA §502; FHWA Bikeway Selection Guide (3.0–3.6 m shared-use path); `tools/check_earth.py` E2.
- **Real Midwest examples**: 1) Indianapolis International Airport cell-phone/pickup curb lanes (39.717, -86.294; IndianaMap: 24 ft dual bypass lanes + ADA curb ramps); 2) Carmel Monon Trail crossings; 3) Battle Creek Amtrak/bus intermodal plaza (42.319, -85.184; NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: List `north_arrivals` in `earthworks[7].ways` (`make_region.py`), widen pickup loop to 6.7 m bypass width, add 2 ADA van stalls + DWS/curb ramps at the `z=317` crosswalk, and widen the 420 m `path` to 3.0 m in `north_station.gd`.
- **Picture**: Not taken yet — staged view `24_north_arrivals_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

## 4. Verbatim Engine Faults Placed in This Section

### `tools/junction_shape.gd` (`2` R2 faults)
```text
JSHAPE R2 fault: (41, -32) at (4050.0, -3250.0): 4 arms (country 0 deg, country 147 deg, country 180 deg, country 328 deg), sharpest corner 32 deg, crossings up to 13.2 m out; not a roundabout, with a corner of 32 deg
JSHAPE R2 fault: (80, -48) at (7950.0, -4850.0): 5 arms (country 0 deg, country 90 deg, country 129 deg, country 233 deg, country 270 deg), sharpest corner 37 deg, crossings up to 11.4 m out; not a roundabout, with 5 arms
```

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 14 | `row_-5_1` | `country` | `country` | 2 | 7.6 | 16000.0 | 360.0 | 5.56 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 17 | `row_-4_3` | `country` | `country` | 2 | 7.6 | 1600.0 | 0.0 | 2.40 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 19 | `row_-3_2` | `country` | `country` | 2 | 7.6 | 1600.0 | 0.0 | 2.00 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 21 | `row_-2_2` | `country` | `country` | 2 | 7.6 | 4800.0 | 245.0 | 4.90 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 23 | `row_-1_2` | `country` | `country` | 2 | 7.6 | 3200.0 | 0.0 | 0.70 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 48 | `col_1_1` | `country` | `country` | 2 | 7.6 | 4800.0 | 0.0 | 1.10 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 50 | `col_2_1` | `country` | `country` | 2 | 7.6 | 6400.0 | 0.0 | 1.30 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 52 | `col_3_1` | `country` | `country` | 2 | 7.6 | 6400.0 | 0.0 | 2.00 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 54 | `col_4_1` | `country` | `country` | 2 | 7.6 | 1600.0 | 0.0 | 2.50 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 55 | `col_4_2` | `country` | `country` | 2 | 7.6 | 1600.0 | 245.0 | 5.00 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 57 | `col_5_1` | `country` | `country` | 2 | 7.6 | 6400.0 | 0.0 | 7.90 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 59 | `col_6_1` | `country` | `country` | 2 | 7.6 | 4800.0 | 0.0 | 2.10 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 60 | `col_6_2` | `country` | `country` | 2 | 7.6 | 1020.6 | 0.0 | 0.30 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 61 | `col_6_2_bridge` | `country` | `country` | 2 | 7.6 | 95.0 *(was 445.0)* | 55.0 | 0.11 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr; level shelf bridge fixed in `#660`) |
| 67 | `lake_town_street_ew` | `country` | `country` | 2 | 7.6 | 400.0 | 0.0 | 0.40 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 68 | `lake_town_street_ns` | `country` | `country` | 2 | 7.6 | 400.0 | 0.0 | 2.40 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 69 | `lake_town_link` | `country` | `country` | 2 | 7.6 | 500.0 | 0.0 | 2.15 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 76 | `lake_road` | `country` | `country` | 2 | 7.6 | 6976.2 | 315.0 | 7.65 | 15.5 | 300.0 | 0 | **WRONG** (white CL/0.3 m shldr) |
| 81 | `damhead_terrace` | `country` | `country` | 2 | 7.6 | 1113.2 | 0.0 | 6.00 | 14.4 | 98.5 | 0 | **WRONG** (white CL/0.3 m shldr) |
| 82 | `damhead_service` | `country` | `country` | 2 | 7.6 | 1187.2 | 0.0 | 8.71 | 8.4 | 203.8 | 0 | **WRONG** (white CL/0.3 m shldr) + >8% grade |
| 83 | `branches_lake_ramp` | `country` | `country` | 2 | 7.6 | 187.8 | 0.0 | 9.02 | 8.1 | 188.6 | 0 | **WRONG** (white CL/0.3 m shldr) + >8% grade |
| 149 | `roundabout_east_end_north` | `country` | `roundabout` | 1 | 4.1 | 102.6 *(was 109.4)* | 0.0 | 0.00 | 22.5 | 17.5 | 0 | **PARTLY FIXED (`#660`)** — `130 m` spacing & level `16.4 m` shelf fixed; `4.1 m`/no apron/16-gon/`WAYS_LOOK` open |
| 150 | `roundabout_east_end_south` | `country` | `roundabout` | 1 | 4.1 | 102.6 *(was 109.4)* | 0.0 | 0.00 | 22.5 | 17.5 | 0 | **PARTLY FIXED (`#660`)** — `130 m` spacing & level `16.5 m` shelf fixed; `4.1 m`/no apron/16-gon/`WAYS_LOOK` open |
| 154 | `north_arrivals` | `main_street` | `main_street` | 2 | 14.0 | 588.1 | 0.0 | 1.61 | 12.3 | 121.0 | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |

### Earthworks Ramps in This Section
| Earthwork | Ramp # | Width (m) | Length (m) | Max Grade (%) | Start -> End |
|---|---:|---:|---:|---:|---|
| `damhead_rowing_bank` | 0 | 3.0 | 66.5 | 8.33 | `[6519.75, -5474.0, 30.55]` -> `[6519.75, -5455.0, 34.0]` |
| `north_arrivals` | 0 | 10.0 | 58.0 | 2.59 | `[750, -10379.5, 28.0]` -> `[808, -10379.5, 29.5]` |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `country_north_east` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
