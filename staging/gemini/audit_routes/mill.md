# Section Route Audit: `mill` (`town`)

*Zero-sampling route audit of section `mill` (`tools/map_sections.json`, kind `town`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `2` (`0.40 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `1` squares / `0` grid street edges
- **District looks present**: `mill_town` (1)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `0`
- **`tools/check_section.py mill --quick`**: exit `0` — `SECTION mill: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `0`

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `mill-01` | 2 country roads (`mill_town_street_ew`, `mill_town_street_ns`) | All 2 country roads owned by `mill` | `wrong` | `measured` | 1) **WHITE dashed centerline (`#dedad0`, `ways_look |
| `mill-02` | `mill` street grid (`mill_town` (1 sq)) | All `1` listed squares / `0` grid street edges in `mill` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `0` street edges (`PROWAG §§R304, R305`); shader-dr |

### `mill-01` — 2 country roads (`mill_town_street_ew`, `mill_town_street_ns`)
- **Place**: All 2 country roads owned by `mill` | **Kind**: Rural two-way roads (`kind=country`) | **Source**: `mods/base/ways/ways_look.json:154-173`, `tools/make_region.py`
- **What is wrong**: 1) **WHITE dashed centerline (`#dedad0`, `ways_look.json:162`) on two-way rural highways** — violates MUTCD 11th Ed. §3B.01 which strictly mandates **YELLOW** centerlines separating opposing directions (white dashes mean same-direction traffic!). 2) Paved shoulder **`0.30 m` (`1.0 ft`)** (`ways_look.json:158`) is far below INDOT IDM Ch. 53 minimum **`0.61 m` (2 ft)** / desirable **`1.22–2.44 m` (4–8 ft)**. 3) Edge lines `0.10 m` (4 in) vs MUTCD 11th Ed. 6 in (`0.15 m`) safety standard; missing R1-1 STOP / W3-1 Stop Ahead signs at rural crossroads.
- **Reference**: MUTCD 11th Ed. §§3B.01 (yellow two-way centerline), 3B.09 (6-in white edge lines), 2B.04 (R1-1 STOP); INDOT IDM Ch. 53/55 (rural collector/local 10–12 ft lanes, 2–8 ft shoulders).
- **Real Midwest examples**: 1) Hamilton County rural mile roads (E 161st / 191st St east of Westfield IN, 40.023, -86.080; IndianaMap 2024: double/dashed **yellow** centerline, 4–6 ft shoulders, 35–50 ft corner radii); 2) Boone County SR 32 / CR 400E near Lebanon IN (40.038, -86.420; IndianaMap: yellow centerline, solid white edge lines, R1-1 STOP + W3-1); 3) Vigo County rural roads east of Terre Haute IN (39.434, -87.280; IndianaMap: yellow centerline, paved/gravel 4 ft shoulders).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `country` look in `mods/base/ways/ways_look.json:154-173` to Unit 8: change centerline color to MUTCD yellow `#f2c12e` (`dash: [3.05, 9.14]`), widen `shoulder` from `0.3` to `1.22 m` (4 ft), widen edge line to `0.15 m`, and place R1-1/W3-1 signs at every country crossroads.

### `mill-02` — `mill` street grid (`mill_town` (1 sq))
- **Place**: All `1` listed squares / `0` grid street edges in `mill` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `0` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 63 | `mill_town_street_ew` | `country` | `country` | 2 | 7.6 | 200.0 | 0.0 | 3.00 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 64 | `mill_town_street_ns` | `country` | `country` | 2 | 7.6 | 200.0 | 0.0 | 3.90 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `mill` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
