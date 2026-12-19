# Section Route Audit: `plat` (`city`)

*Zero-sampling route audit of section `plat` (`tools/map_sections.json`, kind `city`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `0` (`0.00 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `54` squares / `93` grid street edges
- **District looks present**: `downtown` (43), `capitol` (11)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `1`
- **`tools/check_section.py plat --quick`**: exit `1` — `SECTION plat: FAIL (1: S1) (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `6`

## 2. Day Pictures (Staged in `views.json` — Pending Clear Machine per Rule 7)

> *Not yet captured: external `wt_sweep` headless Godot processes were running continuously on this machine during this session. Per Rule 7, windowed `tools/shots.gd` was not launched and no external Godot process was stopped. All views below are staged in [`views.json`](views.json) (midday `hour=11.5`, Mac Metal renderer).*

- Staged view `18_plat_curb_walker` (`views.json`): The Plat walker's eye: 0.18 m vertical granite curb, no curb ramp/DWS, square corner (Metal)

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `plat-01` | `6` multi-arm / acute-angle junctions (`JSHAPE R2 fault`) | `6` junction(s) in `plat` (e.g., `(-750, -950)`) | `wrong` | `measured` | Headless Godot `jshape` flagged **`6` R2 junction faults** in `plat` where arms meet at `<50°` or ≥5 arms without a roun |
| `plat-02` | `plat` street grid (`downtown` (43 sq), `capitol` (11 sq)) | All `54` listed squares / `93` grid street edges in `plat` | `wrong` | `measured` | 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `93` street edges (`PROWAG §§R304, R305`); shader-d |
| `plat-03` | Metro station in `plat` (`S1` FAIL) | Metro station footprint in `plat` | `blocks` | `measured` | `python3 tools/check_section |

### `plat-01` — `6` multi-arm / acute-angle junctions (`JSHAPE R2 fault`)
- **Place**: `6` junction(s) in `plat` (e.g., `(-750, -950)`) | **Kind**: Urban/rural multi-arm or acute (<50°) intersections | **Source**: `tools/junction_shape.gd`, `core/junctions.gd`, `tools/make_region.py`
- **What is wrong**: Headless Godot `jshape` flagged **`6` R2 junction faults** in `plat` where arms meet at `<50°` or ≥5 arms without a roundabout, pushing crosswalks up to `17.6 m` from the intersection center. First example: `(-750.0, -950.0)` — 5 arms (street 0 deg, avenue 45 deg, street 90 deg, country 239 deg, street 270 deg), sharpest corner 31 deg, crossings up to 20.1 m out; not a roundabout, with 5 arms.
- **Reference**: INDOT IDM Ch. 46 (intersection skew ≥ 75° preferred, 60° min; avoid 5+ leg intersections without roundabout); NCHRP Report 1043; `tools/check_section.py` R2.
- **Real Midwest examples**: 1) E 126th St & Keystone Service Roundabout, Carmel IN (39.9711, -86.1184; OSM/IndianaMap 2024: ICD **33.9 m**, 1 lane + truck apron + splitter islands); 2) Rangeline Rd & E 126th St W Roundabout, Carmel IN (39.9707, -86.1286; OSM/IndianaMap 2024: ICD **34.8 m**); 3) SR 32 & Hendricks Dr (I-65 Exit 140), Lebanon IN (40.0343, -86.4532; OSM/IndianaMap 2024: ICD **39.0 m**, 1 lane). Also Carmel Rangeline Rd & Main St (5-leg converted to modern roundabout).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Convert 5-arm rural/arterial hubs (e.g., Damhead `(7950,-4850)`) to Unit 3 roundabouts; realign acute diagonal avenue/street crossings or restrict minor-leg turns and install channelized median islands.

### `plat-02` — `plat` street grid (`downtown` (43 sq), `capitol` (11 sq))
- **Place**: All `54` listed squares / `93` grid street edges in `plat` | **Kind**: 100 m square grid streets, curbs, sidewalks & crossings | **Source**: `core/square.gd:26`, `core/junctions.gd:124-159`, `mods/base/ways/ways_look.json:113-515`, `tools/make_region.py:1018`
- **What is wrong**: 1) **0 curb ramps & 0 detectable warning surfaces (DWS)** across all `93` street edges (`PROWAG §§R304, R305`); shader-drawn grid streets have `kerb_h = 0.0` while kerbed way looks have vertical 0.07–0.22 m curbs. 2) Corner-rounding rollout gate (`region.json:junctions.corners` / `tools/make_region.py:1018`) is **OFF (`0`)** across this entire section, forcing **0.0 m square 90° corners** on every junction. 3) Local streets use a **single 0.24 m (9.4 in) solid yellow centerline** (`ways_look.json:121`), which is non-standard in MUTCD §3B.01 (US uses double solid yellow or dashed yellow 4–6 in lines, or unstriped low-volume residential streets). 4) `ROAD_HALF = 7.0 m` (`14.0 m` / `45.9 ft` carriageway) is oversized for quiet local residential streets (typical Midwest local residential street: `26–32 ft` / `7.9–9.8 m` curb-to-curb). 5) `check_streets.py` FAILS (`STREETS: FAIL (19)` — 0 neighbourhoods registered for all 19 district places).
- **Reference**: US Access Board PROWAG §§R302, R304, R305; MUTCD 11th Ed. §§3B.01, 3B.19, 3C.03; INDOT IDM Ch. 46 & 53; `tools/check_streets.py`.
- **Real Midwest examples**: 1) Battle Creek W Michigan Ave downtown, MI (42.3212, -85.1797; OSM/NAIP: 11–12 ft lanes, ≥5 ft sidewalks, rounded corners, ADA curb ramps + DWS); 2) Terre Haute Wabash Ave downtown, IN (39.4667, -87.4100; OSM/IndianaMap: 8–8.5 ft parking, ≥5 ft sidewalks, continental crosswalks, curb ramps); 3) Carmel Main St & Rangeline Rd, IN (39.9783, -86.1286; OSM/IndianaMap: dual perpendicular curb ramps, 24 in DWS, 10 ft crosswalks).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Enable corner radii globally in `tools/make_region.py:1018` (`corners_gate`) and set non-zero `corner_radius` (`4.5–6.0 m` local, `7.5–9.0 m` arterial) in `ways_look.json`; add Unit 7/9 curb ramps + 0.61 m DWS in `core/ways.gd`; fix single 0.24 m centerline and `street_chips` white centerline to MUTCD yellow.
- **Picture**: Not taken yet — staged view `18_plat_curb_walker` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `plat-03` — Metro station in `plat` (`S1` FAIL)
- **Place**: Metro station footprint in `plat` | **Kind**: Metro station / road interface | **Source**: `tools/check_section.py` (`S1`), `mods/base/maps/region.json` (`lines`)
- **What is wrong**: `python3 tools/check_section.py plat --quick` FAILS **`S1`**: station placement overlaps road/street paving (`SECTION plat: FAIL (1: S1) (4 owed: K1, S2, D2, A1)`), blocking/conflicting with carriageway space; additionally `S2` (paired sidewalk stairs on both sides of the street) is still `OWED`.
- **Reference**: `tools/check_section.py` S1 & S2; 49 CFR Part 37 / PROWAG §R305 (platform safety & tactile edge).
- **Real Midwest examples**: 1) IndyGo Red Line stations, Indianapolis IN (dedicated center-running stations clear of travel lanes); 2) South Shore Line stations, IN; 3) Chicago CTA / Metra grade-separated stations.
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Offset the station block coordinate in `tools/make_region.py` clear of street paving (`S1`), add 0.61 m yellow tactile platform edges, and build paired sidewalk entrance stairs (`S2`).

## 4. Verbatim Engine Faults Placed in This Section

### `tools/junction_shape.gd` (`6` R2 faults)
```text
JSHAPE R2 fault: (-7, -9) at (-750.0, -950.0): 5 arms (street 0 deg, avenue 45 deg, street 90 deg, country 239 deg, street 270 deg), sharpest corner 31 deg, crossings up to 20.1 m out; not a roundabout, with 5 arms
JSHAPE R2 fault: (-6, -8) at (-650.0, -850.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-6, 0) at (-650.0, -50.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-5, -1) at (-550.0, -150.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (1, -1) at (50.0, -150.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (2, 0) at (150.0, -50.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
```

## 5. Complete Zero-Sampling Route Table for This Section

*`plat` owns 0 trunk `ways` in `region.json`; all drivable and walkable routes in this section are its `54` listed squares (`93` grid street edges, judged in `plat-01`), plus block interiors audited in [`blocks.md`](blocks.md).*

### Rail/Metro Crossings in This Section
| Line | `lie` | Way Crossed | `(x, z)` | `dy` (way − line, m) | Skew (°) | Verdict |
|---|---|---|---|---:|---:|---|
| `ditch_line` | `under` | `avenue_south_east` | `(184, -16)` | 7.50 | 74.8 | PASS (underground tunnel) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `plat` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
