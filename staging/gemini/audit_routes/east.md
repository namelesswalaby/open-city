# Section Route Audit: `east` (`city`)

*Zero-sampling route audit of section `east` (`tools/map_sections.json`, kind `city`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `0` (`0.00 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `72` squares / `127` grid street edges
- **District looks present**: `east_side` (72)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `0`
- **`tools/check_section.py east --quick`**: exit `0` — `SECTION east: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `1`

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `east-01` | `1` multi-arm / acute-angle junctions (`JSHAPE R2 fault`) | `1` junction(s) in `east` (e.g., `(1050, -950)`) | `wrong` | `measured` | Headless Godot `jshape` flagged **`1` R2 junction faults** in `east` where arms meet at `<50°` or ≥5 arms without a roun |
| `east-02` | `east` street grid (`east_side` (72 sq)) | All `72` listed squares / `127` grid street edges in `east` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `127` street edges (`PROWAG §§R304, R305`); shader- |

### `east-01` — `1` multi-arm / acute-angle junctions (`JSHAPE R2 fault`)
- **Place**: `1` junction(s) in `east` (e.g., `(1050, -950)`) | **Kind**: Urban/rural multi-arm or acute (<50°) intersections | **Source**: `tools/junction_shape.gd`, `core/junctions.gd`, `tools/make_region.py`
- **What is wrong**: Headless Godot `jshape` flagged **`1` R2 junction faults** in `east` where arms meet at `<50°` or ≥5 arms without a roundabout, pushing crosswalks up to `17.6 m` from the intersection center. First example: `(1050.0, -950.0)` — 5 arms (street 0 deg, street 90 deg, street 180 deg, street 270 deg, avenue 313 deg), sharpest corner 43 deg, crossings up to 14.6 m out; not a roundabout, with 5 arms.
- **Reference**: INDOT IDM Ch. 46 (intersection skew ≥ 75° preferred, 60° min; avoid 5+ leg intersections without roundabout); NCHRP Report 1043; `tools/check_section.py` R2.
- **Real Midwest examples**: 1) E 126th St & Keystone Service Roundabout, Carmel IN (39.9711, -86.1184; OSM/IndianaMap 2024: ICD **33.9 m**, 1 lane + truck apron + splitter islands); 2) Rangeline Rd & E 126th St W Roundabout, Carmel IN (39.9707, -86.1286; OSM/IndianaMap 2024: ICD **34.8 m**); 3) SR 32 & Hendricks Dr (I-65 Exit 140), Lebanon IN (40.0343, -86.4532; OSM/IndianaMap 2024: ICD **39.0 m**, 1 lane). Also Carmel Rangeline Rd & Main St (5-leg converted to modern roundabout).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Convert 5-arm rural/arterial hubs (e.g., Damhead `(7950,-4850)`) to Unit 3 roundabouts; realign acute diagonal avenue/street crossings or restrict minor-leg turns and install channelized median islands.

### `east-02` — `east` street grid (`east_side` (72 sq))
- **Place**: All `72` listed squares / `127` grid street edges in `east` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `127` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

## 4. Verbatim Engine Faults Placed in This Section

### `tools/junction_shape.gd` (`1` R2 faults)
```text
JSHAPE R2 fault: (11, -9) at (1050.0, -950.0): 5 arms (street 0 deg, street 90 deg, street 180 deg, street 270 deg, avenue 313 deg), sharpest corner 43 deg, crossings up to 14.6 m out; not a roundabout, with 5 arms
```

## 5. Complete Zero-Sampling Route Table for This Section

*`east` owns 0 trunk `ways` in `region.json`; all drivable and walkable routes in this section are its `72` listed squares (`127` grid street edges, judged in `east-01`), plus block interiors audited in [`blocks.md`](blocks.md).*

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `east` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
