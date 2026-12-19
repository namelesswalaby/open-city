# Section Route Audit: `stanehollow` (`town`)

*Zero-sampling route audit of section `stanehollow` (`tools/map_sections.json`, kind `town`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `3` (`1.02 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `23` squares / `30` grid street edges
- **District looks present**: `quarry_town` (16), `(default)` (7)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `4` | **Rail crossings**: `0`
- **`tools/check_section.py stanehollow --quick`**: exit `0` — `SECTION stanehollow: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `0`

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `stanehollow-01` | `quarry_town_street_ew`, `quarry_town_street_ns`, `stanehollow_station_road` | All 3 avenues/main streets owned by `stanehollow` | `wrong` | `measured` | 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0 |
| `stanehollow-02` | `stanehollow` street grid (`quarry_town` (16 sq), `(default)` (7 sq)) | All `23` listed squares / `30` grid street edges in `stanehollow` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `30` street edges (`PROWAG §§R304, R305`); shader-d |
| `stanehollow-03` | `stanehollow_quarry` (4 haul ramps) | `(7448..7600, 5350..5525)` — Stanehollow Quarry | `wrong` | `measured` | All 4 quarry bench haul ramps (`10 |

### `stanehollow-01` — `quarry_town_street_ew`, `quarry_town_street_ns`, `stanehollow_station_road`
- **Place**: All 3 avenues/main streets owned by `stanehollow` | **Kind**: Urban arterials / main streets (`avenue`, `main_street`) | **Source**: `mods/base/ways/ways_look.json:51-152, 517-543`, `core/junctions.gd:128, 154`
- **What is wrong**: 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0.15–0.18 m` curbs (`PROWAG §§R304, R305`). 2) Crosswalk stripes `0.70 m` (> 0.61 m MUTCD §3C.03 max), stop-bar setback `1.0 m` (< 1.22 m MUTCD §3B.19 min), and UK-style broken `give_way` lines instead of US shark's teeth. 3) **0 bike lanes** (`MUTCD Part 9`). 4) `avenue_suburb` (0 ways) sets `corner_radius: 0`, and `boulevard`/`ditch_walk` (0) uses a **white** inner median edge line (`ways_look.json:527`) instead of **yellow** (`MUTCD §3B.09`). 5) Traffic signals use fixed `3.0 s` amber (`region.json:traffic_lights`), short for `16 m/s` (36 mph) avenues (ITE formula requires `3.6–4.0 s`).
- **Reference**: MUTCD 11th Ed. §§3B.09, 3B.19, 3C.03, Part 4, Part 9; US Access Board PROWAG §§R302, R304, R305.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `avenue`, `avenue_suburb`, `main_street`, and `boulevard` in `ways_look.json` and `core/ways.gd` to Unit 7 & Unit 9 (curb ramps + DWS, 0.50 m continental stripes, 1.3 m stop-bar setback, yellow median inner edge, rounded corners, optional 1.5–1.8 m bike lanes).

### `stanehollow-02` — `stanehollow` street grid (`quarry_town` (16 sq), `(default)` (7 sq))
- **Place**: All `23` listed squares / `30` grid street edges in `stanehollow` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `30` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places). Note: `street_chips`/`main_street_chips` in Stanehollow ALSO use **white/chalky** centerlines (`#e0dccd`) on two-way streets (violates MUTCD §3B.01 yellow centerline).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

### `stanehollow-03` — `stanehollow_quarry` (4 haul ramps)
- **Place**: `(7448..7600, 5350..5525)` — Stanehollow Quarry | **Kind**: Quarry haul roads (`earthworks[].ramps`) | **Source**: `mods/base/maps/region.json` (`earthworks[1].ramps[0..3]`), `tools/make_quarry_pit.py`
- **What is wrong**: All 4 quarry bench haul ramps (`10.0 m` wide, lengths `55–130.5 m`) run at **`8.7%–10.0%` grade** (`max 10.0%` on ramps 2 & 3) along sheer cut benches without MSHA-required **mid-axle-height outer safety berms** or switchback widening at bench turns.
- **Reference**: MSHA 30 CFR §56.9300 (berms or guardrails required on outer bank of elevated haul roads where a drop-off exists); SME Surface Mining Haul Road Design (≤8–10% grade, 3.5× truck width).
- **Real Midwest examples**: 1) Indiana Limestone / Rogers Group quarries, Bedford & Bloomington IN (38.86, -86.48; IndianaMap: continuous boulder/earth safety berms along bench ramps); 2) Thornton / Lehigh Midwest quarries (NAIP); 3) Martin Marietta Noblesville IN quarry (40.05, -86.01; IndianaMap).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Add continuous outer safety berms (height ≥ 0.75 m) along the drop-off edge of all 4 quarry ramps in `tools/make_quarry_pit.py` and widen switchback landings.

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 70 | `quarry_town_street_ew` | `main_street` | `main_street` | 2 | 14.0 | 400.0 | 0.0 | 1.70 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 71 | `quarry_town_street_ns` | `main_street` | `main_street` | 2 | 14.0 | 400.0 | 0.0 | 0.80 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |
| 153 | `stanehollow_station_road` | `main_street` | `main_street` | 2 | 14.0 | 222.2 | 0.0 | 1.10 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |

### Earthworks Ramps in This Section
| Earthwork | Ramp # | Width (m) | Length (m) | Max Grade (%) | Start -> End |
|---|---:|---:|---:|---:|---|
| `stanehollow_quarry` | 0 | 10.0 | 93.6 | 8.67 | `[7448.0, 5444.0, 66.1]` -> `[7470.0, 5360.0, 58.0]` |
| `stanehollow_quarry` | 1 | 10.0 | 130.5 | 9.20 | `[7484.0, 5350.0, 58.0]` -> `[7495.0, 5480.0, 46.0]` |
| `stanehollow_quarry` | 2 | 10.0 | 75.0 | 10.00 | `[7500.0, 5510.0, 46.0]` -> `[7545.0, 5450.0, 38.5]` |
| `stanehollow_quarry` | 3 | 10.0 | 55.0 | 10.00 | `[7600.0, 5470.0, 38.5]` -> `[7600.0, 5525.0, 33.0]` |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `stanehollow` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
