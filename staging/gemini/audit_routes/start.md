# Section Route Audit: `start` (`city`)

*Zero-sampling route audit of section `start` (`tools/map_sections.json`, kind `city`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `1` (`0.40 km` total; `0.26 km` elevated deck)
- **Listed squares / Grid street edges**: `11` squares / `16` grid street edges
- **District looks present**: `downtown` (11)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **ON (`1`)**
- **Earthworks ramps**: `0` | **Rail crossings**: `0`
- **`tools/check_section.py start --quick`**: exit `1` — `SECTION start: FAIL (1: D1) (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `2`

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `start-01` | `east_bridge` | All 1 avenues/main streets owned by `start` | `wrong` | `measured` | 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0 |
| `start-02` | `2` multi-arm / acute-angle junctions (`JSHAPE R2 fault`) | `2` junction(s) in `start` (e.g., `(50, -750)`) | `wrong` | `measured` | Headless Godot `jshape` flagged **`2` R2 junction faults** in `start` where arms meet at `<50°` or ≥5 arms without a rou |
| `start-03` | `start` street grid (`downtown` (11 sq)) | All `11` listed squares / `16` grid street edges in `start` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `16` street edges (`PROWAG §§R304, R305`); shader-d |
| `start-04` | Home path (`D1` / `check_homes.py` H6 & H7 FAIL) | Home doorway / spawn walk in `start` | `minor` | `measured` | `tools/check_section |

### `start-01` — `east_bridge`
- **Place**: All 1 avenues/main streets owned by `start` | **Kind**: Urban arterials / main streets (`avenue`, `main_street`) | **Source**: `mods/base/ways/ways_look.json:51-152, 517-543`, `core/junctions.gd:128, 154`
- **What is wrong**: 1) **0 curb ramps and 0 detectable warning surfaces (DWS)** across vertical `0.15–0.18 m` curbs (`PROWAG §§R304, R305`). 2) Crosswalk stripes `0.70 m` (> 0.61 m MUTCD §3C.03 max), stop-bar setback `1.0 m` (< 1.22 m MUTCD §3B.19 min), and UK-style broken `give_way` lines instead of US shark's teeth. 3) **0 bike lanes** (`MUTCD Part 9`). 4) `avenue_suburb` (1 ways) sets `corner_radius: 0`, and `boulevard`/`ditch_walk` (0) uses a **white** inner median edge line (`ways_look.json:527`) instead of **yellow** (`MUTCD §3B.09`). 5) Traffic signals use fixed `3.0 s` amber (`region.json:traffic_lights`), short for `16 m/s` (36 mph) avenues (ITE formula requires `3.6–4.0 s`).
- **Reference**: MUTCD 11th Ed. §§3B.09, 3B.19, 3C.03, Part 4, Part 9; US Access Board PROWAG §§R302, R304, R305.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `avenue`, `avenue_suburb`, `main_street`, and `boulevard` in `ways_look.json` and `core/ways.gd` to Unit 7 & Unit 9 (curb ramps + DWS, 0.50 m continental stripes, 1.3 m stop-bar setback, yellow median inner edge, rounded corners, optional 1.5–1.8 m bike lanes).

### `start-02` — `2` multi-arm / acute-angle junctions (`JSHAPE R2 fault`)
- **Place**: `2` junction(s) in `start` (e.g., `(50, -750)`) | **Kind**: Urban/rural multi-arm or acute (<50°) intersections | **Source**: `tools/junction_shape.gd`, `core/junctions.gd`, `tools/make_region.py`
- **What is wrong**: Headless Godot `jshape` flagged **`2` R2 junction faults** in `start` where arms meet at `<50°` or ≥5 arms without a roundabout, pushing crosswalks up to `17.6 m` from the intersection center. First example: `(50.0, -750.0)` — 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms.
- **Reference**: INDOT IDM Ch. 46 (intersection skew ≥ 75° preferred, 60° min; avoid 5+ leg intersections without roundabout); NCHRP Report 1043; `tools/check_section.py` R2.
- **Real Midwest examples**: 1) E 126th St & Keystone Service Roundabout, Carmel IN (39.9711, -86.1184; OSM/IndianaMap 2024: ICD **33.9 m**, 1 lane + truck apron + splitter islands); 2) Rangeline Rd & E 126th St W Roundabout, Carmel IN (39.9707, -86.1286; OSM/IndianaMap 2024: ICD **34.8 m**); 3) SR 32 & Hendricks Dr (I-65 Exit 140), Lebanon IN (40.0343, -86.4532; OSM/IndianaMap 2024: ICD **39.0 m**, 1 lane). Also Carmel Rangeline Rd & Main St (5-leg converted to modern roundabout).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Convert 5-arm rural/arterial hubs (e.g., Damhead `(7950,-4850)`) to Unit 3 roundabouts; realign acute diagonal avenue/street crossings or restrict minor-leg turns and install channelized median islands.

### `start-03` — `start` street grid (`downtown` (11 sq))
- **Place**: All `11` listed squares / `16` grid street edges in `start` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `16` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding gate is **ON (`1`)** in `start` (the ONLY enabled box on the entire map), yet pure grid-street corners (`core/junctions.gd:135`) and `street_*` district looks still force `0.0 m` square corners. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.

### `start-04` — Home path (`D1` / `check_homes.py` H6 & H7 FAIL)
- **Place**: Home doorway / spawn walk in `start` | **Kind**: Residential garden path & doorway walk | **Source**: `tools/check_homes.py`, `mods/base/maps/region.json` (`spawn`, `homes`)
- **What is wrong**: `tools/check_section.py` FAILS **`D1`** because `check_homes.py` fails H6 & H7: global player `spawn` moved to Damhead `(7540, -6031)`, leaving `cottage_spawn` (`start`) with spawn `(-499.4, 41.0)` away from its front garden path.
- **Reference**: `tools/check_homes.py` (H6, H7); PROWAG §R302 (clear doorway path).
- **Real Midwest examples**: Standard Midwest residential front-porch-to-sidewalk walk (1.2–1.5 m concrete walk, clear of obstructions).
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Update `tools/check_homes.py` H6/H7 to test each home's own front-walk anchor rather than assuming global `spawn` sits at `cottage_spawn` (or move `cottage_spawn` reference explicitly).

## 4. Verbatim Engine Faults Placed in This Section

### `tools/junction_shape.gd` (`2` R2 faults)
```text
JSHAPE R2 fault: (1, -7) at (50.0, -750.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (2, -8) at (150.0, -850.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
```

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 143 | `east_bridge` | `avenue` | `avenue_suburb` | 2 | 8.0 | 400.0 | 260.0 | 6.00 | 0.0 | — | 0 | **WRONG** (0 curb ramps/DWS/xwalk) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `start` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
