# Section Route Audit: `wendwater` (`works`)

*Zero-sampling route audit of section `wendwater` (`tools/map_sections.json`, kind `works`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `0` (`0.00 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `40` squares / `66` grid street edges
- **District looks present**: `(default)` (40)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `2`
- **`tools/check_section.py wendwater --quick`**: exit `1` — `SECTION wendwater: FAIL (1: S1) (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `0`

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `wendwater-01` | `wendwater` street grid (`(default)` (40 sq)) | All `40` listed squares / `66` grid street edges in `wendwater` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `66` street edges (`PROWAG §§R304, R305`); shader-d |
| `wendwater-02` | Metro station in `wendwater` (`S1` FAIL) | Metro station footprint in `wendwater` | `blocks` | `measured` | `python3 tools/check_section |

### `wendwater-01` — `wendwater` street grid (`(default)` (40 sq))
- **Place**: All `40` listed squares / `66` grid street edges in `wendwater` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `66` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

### `wendwater-02` — Metro station in `wendwater` (`S1` FAIL)
- **Place**: Metro station footprint in `wendwater` | **Kind**: Metro station / road interface | **Source**: `tools/check_section.py` (`S1`), `mods/base/maps/region.json` (`lines`)
- **What is wrong**: `python3 tools/check_section.py wendwater --quick` FAILS **`S1`**: station placement overlaps road/street paving (`SECTION wendwater: FAIL (1: S1) (4 owed: K1, S2, D2, A1)`), blocking/conflicting with carriageway space; additionally `S2` (paired sidewalk stairs on both sides of the street) is still `OWED`.
- **Reference**: `tools/check_section.py` S1 & S2; 49 CFR Part 37 / PROWAG §R305 (platform safety & tactile edge).
- **Real Midwest examples**: 1) IndyGo Red Line stations, Indianapolis IN (dedicated center-running stations clear of travel lanes); 2) South Shore Line stations, IN; 3) Chicago CTA / Metra grade-separated stations.
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Offset the station block coordinate in `tools/make_region.py` clear of street paving (`S1`), add 0.61 m yellow tactile platform edges, and build paired sidewalk entrance stairs (`S2`).

## 5. Complete Zero-Sampling Route Table for This Section

*`wendwater` owns 0 trunk `ways` in `region.json`; all drivable and walkable routes in this section are its `40` listed squares (`66` grid street edges, judged in `wendwater-01`), plus block interiors audited in [`blocks.md`](blocks.md).*

### Rail/Metro Crossings in This Section
| Line | `lie` | Way Crossed | `(x, z)` | `dy` (way − line, m) | Skew (°) | Verdict |
|---|---|---|---|---:|---:|---|
| `megacorp_wendwater` | `under` | `row_-5_1` | `(-750, -8050)` | 6.01 | 90.0 | PASS (underground tunnel) |
| `megacorp_wendwater` | `under` | `row_-5_1` | `(-750, -8050)` | 6.01 | 90.0 | PASS (underground tunnel) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `wendwater` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
