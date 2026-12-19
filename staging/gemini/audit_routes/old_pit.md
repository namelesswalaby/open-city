# Section Route Audit: `old_pit` (`works`)

*Zero-sampling route audit of section `old_pit` (`tools/map_sections.json`, kind `works`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `2` (`0.65 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `1` squares / `0` grid street edges
- **District looks present**: `(default)` (1)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `1` | **Rail crossings**: `0`
- **`tools/check_section.py old_pit --quick`**: exit `0` — `SECTION old_pit: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `0`

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `old_pit-01` | `old_pit` street grid (`(default)` (1 sq)) | All `1` listed squares / `0` grid street edges in `old_pit` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `0` street edges (`PROWAG §§R304, R305`); shader-dr |
| `old_pit-02` | `old_pit_track` (`kind=dirt_track`, `527 m`) | `(5970, 4630)` — Old Pit | `minor` | `measured` | 1) `old_pit_track` / `old_pit_lane` has `max_grade_pct = 2 |
| `old_pit-03` | `old_pit_lane` (`kind=dirt_track`, `123 m`) | `(6050, 4750)` — Old Pit | `minor` | `measured` | 1) `old_pit_track` / `old_pit_lane` has `max_grade_pct = 1 |

### `old_pit-01` — `old_pit` street grid (`(default)` (1 sq))
- **Place**: All `1` listed squares / `0` grid street edges in `old_pit` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `0` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

### `old_pit-02` — `old_pit_track` (`kind=dirt_track`, `527 m`)
- **Place**: `(5970, 4630)` — Old Pit | **Kind**: Unpaved dirt track / access lane | **Source**: `mods/base/maps/region.json` (`ways[151]`), `mods/base/ways/ways_look.json:358-369`, `tools/make_old_pit.py`
- **What is wrong**: 1) `old_pit_track` / `old_pit_lane` has `max_grade_pct = 2.06%`, `max_bend_deg = 18.1°`, `min_radius_m = 64.7 m`, ragged `0.6 m` edge, 0 delineation posts/berms, and meets the paved road without a paved gravel-control apron (tracking mud onto paved roads). 2) `old_pit` earthwork ramp (`12.0 m × 94.2 m`) climbs at **`10.7%` grade** — exceeding standard 8–10% haul/access road grade limits with no edge safety berm.
- **Reference**: MSHA 30 CFR §56.9300 (safety berms on elevated haul/pit roads); INDOT Driveway Manual (paved apron at unpaved-to-paved road connection); USFS/FHWA Gravel Roads Construction & Maintenance Guide.
- **Real Midwest examples**: 1) Indiana limestone quarry haul roads near Bedford / Bloomington IN (38.86, -86.48; IndianaMap: ≥10 m wide, ≤10% grade, outer stone safety berms); 2) Putnamville / Greencastle IN quarry access aprons (paved apron at highway entry); 3) Vigo County gravel township lanes.
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Cap `old_pit` earthwork ramp grade at ≤8–9% in `tools/make_old_pit.py`, add outer safety berms along the cut edge, and pave a 15 m apron where `old_pit_lane` meets the county road.

### `old_pit-03` — `old_pit_lane` (`kind=dirt_track`, `123 m`)
- **Place**: `(6050, 4750)` — Old Pit | **Kind**: Unpaved dirt track / access lane | **Source**: `mods/base/maps/region.json` (`ways[152]`), `mods/base/ways/ways_look.json:358-369`, `tools/make_old_pit.py`
- **What is wrong**: 1) `old_pit_track` / `old_pit_lane` has `max_grade_pct = 1.1%`, `max_bend_deg = 0.2°`, `min_radius_m = 9486.5 m`, ragged `0.6 m` edge, 0 delineation posts/berms, and meets the paved road without a paved gravel-control apron (tracking mud onto paved roads). 2) `old_pit` earthwork ramp (`12.0 m × 94.2 m`) climbs at **`10.7%` grade** — exceeding standard 8–10% haul/access road grade limits with no edge safety berm.
- **Reference**: MSHA 30 CFR §56.9300 (safety berms on elevated haul/pit roads); INDOT Driveway Manual (paved apron at unpaved-to-paved road connection); USFS/FHWA Gravel Roads Construction & Maintenance Guide.
- **Real Midwest examples**: 1) Indiana limestone quarry haul roads near Bedford / Bloomington IN (38.86, -86.48; IndianaMap: ≥10 m wide, ≤10% grade, outer stone safety berms); 2) Putnamville / Greencastle IN quarry access aprons (paved apron at highway entry); 3) Vigo County gravel township lanes.
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Cap `old_pit` earthwork ramp grade at ≤8–9% in `tools/make_old_pit.py`, add outer safety berms along the cut edge, and pave a 15 m apron where `old_pit_lane` meets the county road.

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 151 | `old_pit_track` | `dirt_track` | `dirt_track` | 2 | 10.0 | 526.7 | 0.0 | 2.06 | 18.1 | 64.7 | 0 | MINOR (dirt track/apron) |
| 152 | `old_pit_lane` | `dirt_track` | `dirt_track` | 2 | 10.0 | 123.2 | 0.0 | 1.10 | 0.2 | 9486.5 | 0 | MINOR (dirt track/apron) |

### Earthworks Ramps in This Section
| Earthwork | Ramp # | Width (m) | Length (m) | Max Grade (%) | Start -> End |
|---|---:|---:|---:|---:|---|
| `old_pit` | 0 | 12.0 | 94.2 | 10.72 | `[6050.0, 4735.0, 35.6]` -> `[6050.1, 4640.8, 25.5]` |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `old_pit` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
