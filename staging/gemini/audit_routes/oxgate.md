# Section Route Audit: `oxgate` (`town`)

*Zero-sampling route audit of section `oxgate` (`tools/map_sections.json`, kind `town`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `2` (`0.80 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `16` squares / `24` grid street edges
- **District looks present**: `farm_town` (16)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `0`
- **`tools/check_section.py oxgate --quick`**: exit `0` — `SECTION oxgate: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `0`

## 2. Day Pictures (Staged in `views.json` — Pending Clear Machine per Rule 7)

> *Not yet captured: external `wt_sweep` headless Godot processes were running continuously on this machine during this session. Per Rule 7, windowed `tools/shots.gd` was not launched and no external Godot process was stopped. All views below are staged in [`views.json`](views.json) (midday `hour=11.5`, Mac Metal renderer).*

- Staged view `20_oxgate_strip_gullys_aerial` (`views.json`): Oxgate highway strip & Gully's aerial: 6.5 m aisle, unmarked pad, no outparcel crosswalks (Metal)

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `oxgate-01` | `farm_town_street_ew`, `farm_town_street_ns` | All 2 avenues/main streets owned by `oxgate` | `wrong` | `measured` | 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0 |
| `oxgate-02` | `oxgate` street grid (`farm_town` (16 sq)) | All `16` listed squares / `24` grid street edges in `oxgate` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `24` street edges (`PROWAG §§R304, R305`); shader-d |

### `oxgate-01` — `farm_town_street_ew`, `farm_town_street_ns`
- **Place**: All 2 avenues/main streets owned by `oxgate` | **Kind**: Urban arterials / main streets (`avenue`, `main_street`) | **Source**: `mods/base/ways/ways_look.json:51-152, 517-543`, `core/junctions.gd:128, 154`
- **What is wrong**: 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0.15–0.18 m` curbs (`PROWAG §§R304, R305`). 2) Crosswalk stripes `0.70 m` (> 0.61 m MUTCD §3C.03 max), stop-bar setback `1.0 m` (< 1.22 m MUTCD §3B.19 min), and UK-style broken `give_way` lines instead of US shark's teeth. 3) **0 bike lanes** (`MUTCD Part 9`). 4) `avenue_suburb` (0 ways) sets `corner_radius: 0`, and `boulevard`/`ditch_walk` (0) uses a **white** inner median edge line (`ways_look.json:527`) instead of **yellow** (`MUTCD §3B.09`). 5) Traffic signals use fixed `3.0 s` amber (`region.json:traffic_lights`), short for `16 m/s` (36 mph) avenues (ITE formula requires `3.6–4.0 s`).
- **Reference**: MUTCD 11th Ed. §§3B.09, 3B.19, 3C.03, Part 4, Part 9; US Access Board PROWAG §§R302, R304, R305.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `avenue`, `avenue_suburb`, `main_street`, and `boulevard` in `ways_look.json` and `core/ways.gd` to Unit 7 & Unit 9 (curb ramps + DWS, 0.50 m continental stripes, 1.3 m stop-bar setback, yellow median inner edge, rounded corners, optional 1.5–1.8 m bike lanes).
- **Picture**: Not taken yet — staged view `20_oxgate_strip_gullys_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `oxgate-02` — `oxgate` street grid (`farm_town` (16 sq))
- **Place**: All `16` listed squares / `24` grid street edges in `oxgate` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `24` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. Note: Oxgate `market_street`/`main_market_street` sets **`kerb.height = 0.22 m` (8.7 in)** — a severe trip/accessibility barrier without curb ramps. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 73 | `farm_town_street_ew` | `main_street` | `main_street` | 2 | 14.0 | 400.0 | 0.0 | 0.20 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 74 | `farm_town_street_ns` | `main_street` | `main_street` | 2 | 14.0 | 400.0 | 0.0 | 0.30 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `oxgate` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
