# Section Route Audit: `centre` (`city`)

*Zero-sampling route audit of section `centre` (`tools/map_sections.json`, kind `city`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `9` (`3.13 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `36` squares / `72` grid street edges
- **District looks present**: `downtown` (36)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `1`
- **`tools/check_section.py centre --quick`**: exit `0` — `SECTION centre: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `9`

## 2. Day Pictures (Staged in `views.json` — Pending Clear Machine per Rule 7)

> *Not yet captured: external `wt_sweep` headless Godot processes were running continuously on this machine during this session. Per Rule 7, windowed `tools/shots.gd` was not launched and no external Godot process was stopped. All views below are staged in [`views.json`](views.json) (midday `hour=11.5`, Mac Metal renderer).*

- Staged view `15_circle_aerial` (`views.json`): Monument Circle aerial: 132 m ICD, 19-sided polygon, undrawn junctions (Metal)
- Staged view `16_circle_walker` (`views.json`): Monument Circle walker's eye: vertical 0.15 m curb, no curb ramps/DWS (Metal)
- Staged view `17_centre_6arm_junction` (`views.json`): Centre 6-arm acute 45° avenue/street junction (`JSHAPE R2 fault`) (Metal)

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `centre-01` | `circle` (`kind=avenue`, ICD `131.99 m` / `433 ft`) | `(-250, -450)` — Downtown Monument Circle | `wrong` | `measured` | 1) 19-sided polygon (`20 |
| `centre-02` | `avenue_north_east`, `avenue_south_east`, `avenue_south_west`, `avenue_north_west`, `axis_north`, `axis_east` (+2 more) | All 8 avenues/main streets owned by `centre` | `wrong` | `measured` | 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0 |
| `centre-03` | `9` multi-arm / acute-angle junctions (`JSHAPE R2 fault`) | `9` junction(s) in `centre` (e.g., `(-550, -750)`) | `wrong` | `measured` | Headless Godot `jshape` flagged **`9` R2 junction faults** in `centre` where arms meet at `<50°` or ≥5 arms without a ro |
| `centre-04` | `centre` street grid (`downtown` (36 sq)) | All `36` listed squares / `72` grid street edges in `centre` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `72` street edges (`PROWAG §§R304, R305`); shader-d |

### `centre-01` — `circle` (`kind=avenue`, ICD `131.99 m` / `433 ft`)
- **Place**: `(-250, -450)` — Downtown Monument Circle | **Kind**: Civic roundabout / rotary (`avenue`) | **Source**: `tools/make_region.py:407`, `core/ways.gd:158`, `mods/base/maps/region.json` (`ways[25]`)
- **What is wrong**: 1) 19-sided polygon (`20.4 m` chords < `BEND_SHORT = 40.0 m`), causing `core/ways.gd` to skip junction ground/corner/crosswalk rendering where all 4 avenues meet the Circle. 2) `8.0 m` circulatory paving lacks MUTCD Ch. 3D **yield lines ('shark's teeth')**, circulatory lane-use arrows, splitter pedestrian refuges, and PROWAG curb ramps/DWS across its 0.15 m vertical curbs.
- **Reference**: MUTCD 11th Ed. Ch. 3D (Circular Intersection Markings); PROWAG §§R304, R305; `core/ways.gd:158`.
- **Real Midwest examples**: 1) Monument Circle, Indianapolis IN (39.7684, -86.1581; IndianaMap: full brick/paver circulatory roadway, marked brick crosswalks, flush curb transitions); 1) E 126th St & Keystone Service Roundabout, Carmel IN (39.9711, -86.1184; OSM/IndianaMap 2024: ICD **33.9 m**, 1 lane + truck apron + splitter islands); 2) Rangeline Rd & E 126th St W Roundabout, Carmel IN (39.9707, -86.1286; OSM/IndianaMap 2024: ICD **34.8 m**); 3) SR 32 & Hendricks Dr (I-65 Exit 140), Lebanon IN (40.0343, -86.4532; OSM/IndianaMap 2024: ICD **39.0 m**, 1 lane).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Allow `circle` junctions in `core/ways.gd:_drawable()` (override `BEND_SHORT` for circular ways), tessellate `circle` to ≥48 vertices, and add MUTCD Ch. 3D yield markings + Unit 9 curb-ramp crosswalks at all 4 avenue entries.
- **Picture**: Not taken yet — staged view `15_circle_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `centre-02` — `avenue_north_east`, `avenue_south_east`, `avenue_south_west`, `avenue_north_west`, `axis_north`, `axis_east` (+2 more)
- **Place**: All 8 avenues/main streets owned by `centre` | **Kind**: Urban arterials / main streets (`avenue`, `main_street`) | **Source**: `mods/base/ways/ways_look.json:51-152, 517-543`, `core/junctions.gd:128, 154`
- **What is wrong**: 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0.15–0.18 m` curbs (`PROWAG §§R304, R305`). 2) Crosswalk stripes `0.70 m` (> 0.61 m MUTCD §3C.03 max), stop-bar setback `1.0 m` (< 1.22 m MUTCD §3B.19 min), and UK-style broken `give_way` lines instead of US shark's teeth. 3) **0 bike lanes** (`MUTCD Part 9`). 4) `avenue_suburb` (0 ways) sets `corner_radius: 0`, and `boulevard`/`ditch_walk` (0) uses a **white** inner median edge line (`ways_look.json:527`) instead of **yellow** (`MUTCD §3B.09`). 5) Traffic signals use fixed `3.0 s` amber (`region.json:traffic_lights`), short for `16 m/s` (36 mph) avenues (ITE formula requires `3.6–4.0 s`).
- **Reference**: MUTCD 11th Ed. §§3B.09, 3B.19, 3C.03, Part 4, Part 9; US Access Board PROWAG §§R302, R304, R305.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `avenue`, `avenue_suburb`, `main_street`, and `boulevard` in `ways_look.json` and `core/ways.gd` to Unit 7 & Unit 9 (curb ramps + DWS, 0.50 m continental stripes, 1.3 m stop-bar setback, yellow median inner edge, rounded corners, optional 1.5–1.8 m bike lanes).
- **Picture**: Not taken yet — staged view `15_circle_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `centre-03` — `9` multi-arm / acute-angle junctions (`JSHAPE R2 fault`)
- **Place**: `9` junction(s) in `centre` (e.g., `(-550, -750)`) | **Kind**: Urban/rural multi-arm or acute (<50°) intersections | **Source**: `tools/junction_shape.gd`, `core/junctions.gd`, `tools/make_region.py`
- **What is wrong**: Headless Godot `jshape` flagged **`9` R2 junction faults** in `centre` where arms meet at `<50°` or ≥5 arms without a roundabout, pushing crosswalks up to `17.6 m` from the intersection center. First example: `(-550.0, -750.0)` — 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms.
- **Reference**: INDOT IDM Ch. 46 (intersection skew ≥ 75° preferred, 60° min; avoid 5+ leg intersections without roundabout); NCHRP Report 1043; `tools/check_section.py` R2.
- **Real Midwest examples**: 1) E 126th St & Keystone Service Roundabout, Carmel IN (39.9711, -86.1184; OSM/IndianaMap 2024: ICD **33.9 m**, 1 lane + truck apron + splitter islands); 2) Rangeline Rd & E 126th St W Roundabout, Carmel IN (39.9707, -86.1286; OSM/IndianaMap 2024: ICD **34.8 m**); 3) SR 32 & Hendricks Dr (I-65 Exit 140), Lebanon IN (40.0343, -86.4532; OSM/IndianaMap 2024: ICD **39.0 m**, 1 lane). Also Carmel Rangeline Rd & Main St (5-leg converted to modern roundabout).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Convert 5-arm rural/arterial hubs (e.g., Damhead `(7950,-4850)`) to Unit 3 roundabouts; realign acute diagonal avenue/street crossings or restrict minor-leg turns and install channelized median islands.
- **Picture**: Not taken yet — staged view `17_centre_6arm_junction` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `centre-04` — `centre` street grid (`downtown` (36 sq))
- **Place**: All `36` listed squares / `72` grid street edges in `centre` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `72` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

## 4. Verbatim Engine Faults Placed in This Section

### `tools/junction_shape.gd` (`9` R2 faults)
```text
JSHAPE R2 fault: (-5, -7) at (-550.0, -750.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-4, -6) at (-450.0, -650.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-4, -2) at (-450.0, -250.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-3, -5) at (-350.0, -550.0): 6 arms (street 0 deg, avenue 43 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 43 deg, crossings up to 18.4 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-3, -3) at (-350.0, -350.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 317 deg), sharpest corner 43 deg, crossings up to 18.4 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-1, -5) at (-150.0, -550.0): 6 arms (street 0 deg, street 90 deg, avenue 130 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 40 deg, crossings up to 20.3 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-1, -3) at (-150.0, -350.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 230 deg, street 270 deg), sharpest corner 40 deg, crossings up to 20.3 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (0, -6) at (-50.0, -650.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (0, -2) at (-50.0, -250.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
```

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 3 | `circle` | `avenue` | `avenue` | 2 | 8.0 | 387.8 | 0.0 | 0.68 | 19.2 | 61.1 | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 4 | `avenue_north_east` | `avenue` | `avenue+override(beyond,name)` | 4 | 15.0 | 646.0 | 0.0 | 0.17 | 5.5 | 792.5 | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 5 | `avenue_south_east` | `avenue` | `avenue+override(beyond,name)` | 4 | 15.0 | 646.0 | 0.0 | 0.24 | 5.5 | 792.5 | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 6 | `avenue_south_west` | `avenue` | `avenue+override(beyond,name)` | 4 | 15.0 | 645.2 | 0.0 | 0.99 | 1.8 | 2346.2 | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 7 | `avenue_north_west` | `avenue` | `avenue+override(beyond,name)` | 4 | 15.0 | 645.2 | 0.0 | 0.46 | 1.8 | 2346.2 | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 8 | `axis_north` | `avenue` | `avenue` | 2 | 8.0 | 38.5 | 0.0 | 0.18 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 9 | `axis_east` | `avenue` | `avenue` | 2 | 8.0 | 38.0 | 0.0 | 0.30 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 10 | `axis_south` | `avenue` | `avenue` | 2 | 8.0 | 38.5 | 0.0 | 0.10 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 11 | `axis_west` | `avenue` | `avenue` | 2 | 8.0 | 40.1 | 0.0 | 0.73 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |

### Rail/Metro Crossings in This Section
| Line | `lie` | Way Crossed | `(x, z)` | `dy` (way − line, m) | Skew (°) | Verdict |
|---|---|---|---|---:|---:|---|
| `megacorp_wendwater` | `under` | `avenue_north_west` | `(-369, -569)` | 6.02 | 45.0 | PASS (underground tunnel) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `centre` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
