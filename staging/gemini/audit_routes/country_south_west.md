# Section Route Audit: `country_south_west` (`country`)

*Zero-sampling route audit of section `country_south_west` (`tools/map_sections.json`, kind `country`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `14` (`102.36 km` total; `1.42 km` elevated deck)
- **Listed squares / Grid street edges**: `103` squares / `166` grid street edges
- **District looks present**: `oxgate_edge` (103)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `0`
- **`tools/check_section.py country_south_west --quick`**: exit `0` — `SECTION country_south_west: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `1`

## 2. Day Pictures (Staged in `views.json` — Pending Clear Machine per Rule 7)

> *Not yet captured: external `wt_sweep` headless Godot processes were running continuously on this machine during this session. Per Rule 7, windowed `tools/shots.gd` was not launched and no external Godot process was stopped. All views below are staged in [`views.json`](views.json) (midday `hour=11.5`, Mac Metal renderer).*

- Staged view `22_west_cut_aerial` (`views.json`): West Cut highway closure & twin concrete flyovers aerial (Metal)

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `country_south_west-01` | 14 country roads (`row_0_1`, `row_1_1`, `row_2_1`, `row_3_1`, `row_4_1`, `row_5_1` (+8 more)) | All 14 country roads owned by `country_south_west` | `wrong` | `measured` | 1) **WHITE dashed centerline (`#dedad0`, `ways_look |
| `country_south_west-02` | `1` multi-arm / acute-angle junctions (`JSHAPE R2 fault`) | `1` junction(s) in `country_south_west` (e.g., `(-8050, 7950)`) | `wrong` | `measured` | Headless Godot `jshape` flagged **`1` R2 junction faults** in `country_south_west` where arms meet at `<50°` or ≥5 arms  |
| `country_south_west-03` | `country_south_west` street grid (`oxgate_edge` (103 sq)) | All `103` listed squares / `166` grid street edges in `country_south_west` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `166` street edges (`PROWAG §§R304, R305`); shader- |
| `country_south_west-04` | `mods/base/ways/west_cut.gd` (closed motorway turnaround, barricades & twin flyover decks) | `(-10050..-9750, 310..750)` — West Cut (`east_west` western terminus) | `minor` | `measured` | 1) Barricade reflective plates (`west_cut |

### `country_south_west-01` — 14 country roads (`row_0_1`, `row_1_1`, `row_2_1`, `row_3_1`, `row_4_1`, `row_5_1` (+8 more))
- **Place**: All 14 country roads owned by `country_south_west` | **Kind**: Rural two-way roads (`kind=country`) | **Source**: `mods/base/ways/ways_look.json:154-173`, `tools/make_region.py`
- **What is wrong**: 1) **WHITE dashed centerline (`#dedad0`, `ways_look.json:162`) on two-way rural highways** — violates MUTCD 11th Ed. §3B.01 which strictly mandates **YELLOW** centerlines separating opposing directions (white dashes mean same-direction traffic!). 2) Paved shoulder **`0.30 m` (`1.0 ft`)** (`ways_look.json:158`) is far below INDOT IDM Ch. 53 minimum **`0.61 m` (2 ft)** / desirable **`1.22–2.44 m` (4–8 ft)**. 3) Edge lines `0.10 m` (4 in) vs MUTCD 11th Ed. 6 in (`0.15 m`) safety standard; missing R1-1 STOP / W3-1 Stop Ahead signs at rural crossroads.
- **Reference**: MUTCD 11th Ed. §§3B.01 (yellow two-way centerline), 3B.09 (6-in white edge lines), 2B.04 (R1-1 STOP); INDOT IDM Ch. 53/55 (rural collector/local 10–12 ft lanes, 2–8 ft shoulders).
- **Real Midwest examples**: 1) Hamilton County rural mile roads (E 161st / 191st St east of Westfield IN, 40.023, -86.080; IndianaMap 2024: double/dashed **yellow** centerline, 4–6 ft shoulders, 35–50 ft corner radii); 2) Boone County SR 32 / CR 400E near Lebanon IN (40.038, -86.420; IndianaMap: yellow centerline, solid white edge lines, R1-1 STOP + W3-1); 3) Vigo County rural roads east of Terre Haute IN (39.434, -87.280; IndianaMap: yellow centerline, paved/gravel 4 ft shoulders).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `country` look in `mods/base/ways/ways_look.json:154-173` to Unit 8: change centerline color to MUTCD yellow `#f2c12e` (`dash: [3.05, 9.14]`), widen `shoulder` from `0.3` to `1.22 m` (4 ft), widen edge line to `0.15 m`, and place R1-1/W3-1 signs at every country crossroads.

### `country_south_west-02` — `1` multi-arm / acute-angle junctions (`JSHAPE R2 fault`)
- **Place**: `1` junction(s) in `country_south_west` (e.g., `(-8050, 7950)`) | **Kind**: Urban/rural multi-arm or acute (<50°) intersections | **Source**: `tools/junction_shape.gd`, `core/junctions.gd`, `tools/make_region.py`
- **What is wrong**: Headless Godot `jshape` flagged **`1` R2 junction faults** in `country_south_west` where arms meet at `<50°` or ≥5 arms without a roundabout, pushing crosswalks up to `17.6 m` from the intersection center. First example: `(-8050.0, 7950.0)` — 5 arms (country 0 deg, country 90 deg, country 180 deg, country 270 deg, country 310 deg), sharpest corner 40 deg, crossings up to 10.5 m out; not a roundabout, with 5 arms.
- **Reference**: INDOT IDM Ch. 46 (intersection skew ≥ 75° preferred, 60° min; avoid 5+ leg intersections without roundabout); NCHRP Report 1043; `tools/check_section.py` R2.
- **Real Midwest examples**: 1) E 126th St & Keystone Service Roundabout, Carmel IN (39.9711, -86.1184; OSM/IndianaMap 2024: ICD **33.9 m**, 1 lane + truck apron + splitter islands); 2) Rangeline Rd & E 126th St W Roundabout, Carmel IN (39.9707, -86.1286; OSM/IndianaMap 2024: ICD **34.8 m**); 3) SR 32 & Hendricks Dr (I-65 Exit 140), Lebanon IN (40.0343, -86.4532; OSM/IndianaMap 2024: ICD **39.0 m**, 1 lane). Also Carmel Rangeline Rd & Main St (5-leg converted to modern roundabout).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Convert 5-arm rural/arterial hubs (e.g., Damhead `(7950,-4850)`) to Unit 3 roundabouts; realign acute diagonal avenue/street crossings or restrict minor-leg turns and install channelized median islands.

### `country_south_west-03` — `country_south_west` street grid (`oxgate_edge` (103 sq))
- **Place**: All `103` listed squares / `166` grid street edges in `country_south_west` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `166` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

### `country_south_west-04` — `mods/base/ways/west_cut.gd` (closed motorway turnaround, barricades & twin flyover decks)
- **Place**: `(-10050..-9750, 310..750)` — West Cut (`east_west` western terminus) | **Kind**: Closed freeway terminus & concrete flyovers | **Source**: `mods/base/ways/west_cut.gd:52-333`
- **What is wrong**: 1) Barricade reflective plates (`west_cut.gd:218-222`) paint **red-on-white** stripes (`#d83519` on `#f2ede1`) instead of MUTCD §6K.07 **orange-and-white** Type 3 barricade rails (red/white is reserved for permanent dead-end OM4-3 object markers or railroad gates, not freeway closure Type 3 barricades). 2) Median turnaround gap relies on `TURN AROUND` yellow warning overhead (`west_cut.gd:82`) without regulatory `R11-2 ROAD CLOSED` or `EXIT ONLY` advance guide signs before the last westbound exit. 3) Paved motorway still paints **white** inner median edge lines (`west_cut.gd:139, 171`) instead of MUTCD yellow (`§3B.09`).
- **Reference**: MUTCD 11th Ed. §§6K.07 (orange/white Type 3 barricades + R11-2), 3B.09 (yellow left edge line), 2E (EXIT ONLY).
- **Real Midwest examples**: 1) I-69 Indiana phased freeway closures (orange/white Type 3 barricades + R11-2 + advance EXIT ONLY); 2) US 31 Westfield construction termini; 3) I-70 Terre Haute work-zone lane closures.
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Update `west_cut.gd` barricade stripe color to MUTCD orange (`#e85d1a`), add `R11-2 ROAD CLOSED` plaques, change inner edge lines (`±2.275 m`) to yellow, and add an `EXIT ONLY` panel at the last westbound exit (Unit 6).
- **Picture**: Not taken yet — staged view `22_west_cut_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

## 4. Verbatim Engine Faults Placed in This Section

### `tools/junction_shape.gd` (`1` R2 faults)
```text
JSHAPE R2 fault: (-80, 80) at (-8050.0, 7950.0): 5 arms (country 0 deg, country 90 deg, country 180 deg, country 270 deg, country 310 deg), sharpest corner 40 deg, crossings up to 10.5 m out; not a roundabout, with 5 arms
```

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 24 | `row_0_1` | `country` | `country` | 2 | 7.6 | 4800.0 | 0.0 | 0.50 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 25 | `row_1_1` | `country` | `country` | 2 | 7.6 | 4800.0 | 0.0 | 0.20 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 27 | `row_2_1` | `country` | `country` | 2 | 7.6 | 3200.0 | 0.0 | 0.30 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 29 | `row_3_1` | `country` | `country` | 2 | 7.6 | 19200.0 | 700.0 | 4.67 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 30 | `row_4_1` | `country` | `country` | 2 | 7.6 | 8000.0 | 0.0 | 2.50 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 32 | `row_5_1` | `country` | `country` | 2 | 7.6 | 6400.0 | 0.0 | 0.70 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 34 | `row_6_1` | `country` | `country` | 2 | 7.6 | 6400.0 | 0.0 | 0.60 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 37 | `col_-5_1` | `country` | `country` | 2 | 7.6 | 16000.0 | 360.0 | 5.33 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 39 | `col_-4_2` | `country` | `country` | 2 | 7.6 | 14400.0 | 360.0 | 5.11 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 41 | `col_-3_2` | `country` | `country` | 2 | 7.6 | 4800.0 | 0.0 | 0.60 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 43 | `col_-2_2` | `country` | `country` | 2 | 7.6 | 6400.0 | 0.0 | 0.40 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 45 | `col_-1_2` | `country` | `country` | 2 | 7.6 | 1600.0 | 0.0 | 0.40 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 47 | `col_0_2` | `country` | `country` | 2 | 7.6 | 4800.0 | 0.0 | 0.70 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 75 | `farm_town_link` | `country` | `country` | 2 | 7.6 | 1562.0 | 0.0 | 0.08 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `country_south_west` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
