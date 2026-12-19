# Section Route Audit: `west` (`city`)

*Zero-sampling route audit of section `west` (`tools/map_sections.json`, kind `city`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `0` (`0.00 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `110` squares / `196` grid street edges
- **District looks present**: `industry` (110)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `0`
- **`tools/check_section.py west --quick`**: exit `1` — `SECTION west: FAIL (1: D1) (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `0`

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `west-01` | `west` street grid (`industry` (110 sq)) | All `110` listed squares / `196` grid street edges in `west` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `196` street edges (`PROWAG §§R304, R305`); shader- |
| `west-02` | Home path (`D1` / `check_homes.py` H6 & H7 FAIL) | Home doorway / spawn walk in `west` | `minor` | `measured` | `tools/check_section |

### `west-01` — `west` street grid (`industry` (110 sq))
- **Place**: All `110` listed squares / `196` grid street edges in `west` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `196` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

### `west-02` — Home path (`D1` / `check_homes.py` H6 & H7 FAIL)
- **Place**: Home doorway / spawn walk in `west` | **Kind**: Residential garden path & doorway walk | **Source**: `tools/check_homes.py`, `mods/base/maps/region.json` (`spawn`, `homes`)
- **What is wrong**: `tools/check_section.py` FAILS **`D1`** because `check_homes.py` fails H6 & H7: global player `spawn` moved to Damhead `(7540, -6031)`, leaving `cottage_spawn` (`start`) with spawn `(-499.4, 41.0)` away from its front garden path.
- **Reference**: `tools/check_homes.py` (H6, H7); PROWAG §R302 (clear doorway path).
- **Real Midwest examples**: Standard Midwest residential front-porch-to-sidewalk walk (1.2–1.5 m concrete walk, clear of obstructions).
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Update `tools/check_homes.py` H6/H7 to test each home's own front-walk anchor rather than assuming global `spawn` sits at `cottage_spawn` (or move `cottage_spawn` reference explicitly).

## 5. Complete Zero-Sampling Route Table for This Section

*`west` owns 0 trunk `ways` in `region.json`; all drivable and walkable routes in this section are its `110` listed squares (`196` grid street edges, judged in `west-01`), plus block interiors audited in [`blocks.md`](blocks.md).*

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `west` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
