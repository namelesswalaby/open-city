# Section Route Audit: `country_north_west` (`country`)

*Zero-sampling route audit of section `country_north_west` (`tools/map_sections.json`, kind `country`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `15` (`119.81 km` total; `3.86 km` elevated deck)
- **Listed squares / Grid street edges**: `0` squares / `0` grid street edges
- **District looks present**: None (open country / road section)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `2`
- **`tools/check_section.py country_north_west --quick`**: exit `0` — `SECTION country_north_west: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `0`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `3`

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `country_north_west-01` | 15 country roads (`old_highway`, `row_-6_1`, `row_-4_1`, `row_-4_2`, `row_-3_1`, `row_-2_1` (+9 more)) | All 15 country roads owned by `country_north_west` | `wrong` | `measured` | 1) **WHITE dashed centerline (`#dedad0`, `ways_look |
| `country_north_west-02` | `3` multi-arm / acute-angle junctions (`JSHAPE R2 fault`) | `3` junction(s) in `country_north_west` (e.g., `(-3250, -5080)`) | `wrong` | `measured` | Headless Godot `jshape` flagged **`3` R2 junction faults** in `country_north_west` where arms meet at `<50°` or ≥5 arms  |

### `country_north_west-01` — 15 country roads (`old_highway`, `row_-6_1`, `row_-4_1`, `row_-4_2`, `row_-3_1`, `row_-2_1` (+9 more))
- **Place**: All 15 country roads owned by `country_north_west` | **Kind**: Rural two-way roads (`kind=country`) | **Source**: `mods/base/ways/ways_look.json:154-173`, `tools/make_region.py`
- **What is wrong**: 1) **WHITE dashed centerline (`#dedad0`, `ways_look.json:162`) on two-way rural highways** — violates MUTCD 11th Ed. §3B.01 which strictly mandates **YELLOW** centerlines separating opposing directions (white dashes mean same-direction traffic!). 2) Paved shoulder **`0.30 m` (`1.0 ft`)** (`ways_look.json:158`) is far below INDOT IDM Ch. 53 minimum **`0.61 m` (2 ft)** / desirable **`1.22–2.44 m` (4–8 ft)**. 3) Edge lines `0.10 m` (4 in) vs MUTCD 11th Ed. 6 in (`0.15 m`) safety standard; missing R1-1 STOP / W3-1 Stop Ahead signs at rural crossroads.
- **Reference**: MUTCD 11th Ed. §§3B.01 (yellow two-way centerline), 3B.09 (6-in white edge lines), 2B.04 (R1-1 STOP); INDOT IDM Ch. 53/55 (rural collector/local 10–12 ft lanes, 2–8 ft shoulders).
- **Real Midwest examples**: 1) Hamilton County rural mile roads (E 161st / 191st St east of Westfield IN, 40.023, -86.080; IndianaMap 2024: double/dashed **yellow** centerline, 4–6 ft shoulders, 35–50 ft corner radii); 2) Boone County SR 32 / CR 400E near Lebanon IN (40.038, -86.420; IndianaMap: yellow centerline, solid white edge lines, R1-1 STOP + W3-1); 3) Vigo County rural roads east of Terre Haute IN (39.434, -87.280; IndianaMap: yellow centerline, paved/gravel 4 ft shoulders).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `country` look in `mods/base/ways/ways_look.json:154-173` to Unit 8: change centerline color to MUTCD yellow `#f2c12e` (`dash: [3.05, 9.14]`), widen `shoulder` from `0.3` to `1.22 m` (4 ft), widen edge line to `0.15 m`, and place R1-1/W3-1 signs at every country crossroads.

### `country_north_west-02` — `3` multi-arm / acute-angle junctions (`JSHAPE R2 fault`)
- **Place**: `3` junction(s) in `country_north_west` (e.g., `(-3250, -5080)`) | **Kind**: Urban/rural multi-arm or acute (<50°) intersections | **Source**: `tools/junction_shape.gd`, `core/junctions.gd`, `tools/make_region.py`
- **What is wrong**: Headless Godot `jshape` flagged **`3` R2 junction faults** in `country_north_west` where arms meet at `<50°` or ≥5 arms without a roundabout, pushing crosswalks up to `17.6 m` from the intersection center. First example: `(-3250.0, -5080.4)` — 4 arms (country 51 deg, country 90 deg, country 230 deg, country 270 deg), sharpest corner 39 deg, crossings up to 10.7 m out; not a roundabout, with a corner of 39 deg.
- **Reference**: INDOT IDM Ch. 46 (intersection skew ≥ 75° preferred, 60° min; avoid 5+ leg intersections without roundabout); NCHRP Report 1043; `tools/check_section.py` R2.
- **Real Midwest examples**: 1) E 126th St & Keystone Service Roundabout, Carmel IN (39.9711, -86.1184; OSM/IndianaMap 2024: ICD **33.9 m**, 1 lane + truck apron + splitter islands); 2) Rangeline Rd & E 126th St W Roundabout, Carmel IN (39.9707, -86.1286; OSM/IndianaMap 2024: ICD **34.8 m**); 3) SR 32 & Hendricks Dr (I-65 Exit 140), Lebanon IN (40.0343, -86.4532; OSM/IndianaMap 2024: ICD **39.0 m**, 1 lane). Also Carmel Rangeline Rd & Main St (5-leg converted to modern roundabout).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Convert 5-arm rural/arterial hubs (e.g., Damhead `(7950,-4850)`) to Unit 3 roundabouts; realign acute diagonal avenue/street crossings or restrict minor-leg turns and install channelized median islands.

## 4. Verbatim Engine Faults Placed in This Section

### `tools/junction_shape.gd` (`3` R2 faults)
```text
JSHAPE R2 fault: (753, 1048576) at (-3250.0, -5080.4): 4 arms (country 51 deg, country 90 deg, country 230 deg, country 270 deg), sharpest corner 39 deg, crossings up to 10.7 m out; not a roundabout, with a corner of 39 deg
JSHAPE R2 fault: (786, 1048576) at (-6330.1, -7390.8): 4 arms (country 37 deg, country 80 deg, country 217 deg, country 260 deg), sharpest corner 43 deg, crossings up to 9.6 m out; not a roundabout, with a corner of 43 deg
JSHAPE R2 fault: (818, 1048576) at (-9376.0, -9650.0): 4 arms (country 0 deg, country 37 deg, country 180 deg, country 217 deg), sharpest corner 37 deg, crossings up to 11.5 m out; not a roundabout, with a corner of 37 deg
```

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 12 | `old_highway` | `country` | `country` | 2 | 7.6 | 12946.5 | 360.0 | 4.89 | 1.3 | 5069.4 | 0 | **WRONG** (white CL/0.3 m shldr) |
| 13 | `row_-6_1` | `country` | `country` | 2 | 7.6 | 19200.0 | 360.0 | 5.78 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 15 | `row_-4_1` | `country` | `country` | 2 | 7.6 | 1600.0 | 0.0 | 0.40 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 16 | `row_-4_2` | `country` | `country` | 2 | 7.6 | 9600.0 | 360.0 | 5.33 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 18 | `row_-3_1` | `country` | `country` | 2 | 7.6 | 14400.0 | 705.0 | 4.89 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 20 | `row_-2_1` | `country` | `country` | 2 | 7.6 | 6400.0 | 0.0 | 1.70 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 22 | `row_-1_1` | `country` | `country` | 2 | 7.6 | 4800.0 | 0.0 | 0.90 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 36 | `col_-6_1` | `country` | `country` | 2 | 7.6 | 19200.0 | 700.0 | 5.11 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 38 | `col_-4_1` | `country` | `country` | 2 | 7.6 | 1600.0 | 0.0 | 0.70 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 40 | `col_-3_1` | `country` | `country` | 2 | 7.6 | 11200.0 | 700.0 | 6.67 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 42 | `col_-2_1` | `country` | `country` | 2 | 7.6 | 6400.0 | 345.0 | 3.24 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 44 | `col_-1_1` | `country` | `country` | 2 | 7.6 | 4800.0 | 0.0 | 0.40 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 46 | `col_0_1` | `country` | `country` | 2 | 7.6 | 4800.0 | 0.0 | 0.70 | 0.0 | — | 0 | **WRONG** (white CL/0.3 m shldr) |
| 65 | `mill_town_link` | `country` | `country` | 2 | 7.6 | 1118.0 | 0.0 | 4.72 | 0.1 | 49536.6 | 0 | **WRONG** (white CL/0.3 m shldr) |
| 66 | `mill_town_bridge` | `country` | `country` | 2 | 7.6 | 1746.4 | 330.0 | 3.34 | 0.2 | 9282.7 | 0 | **WRONG** (white CL/0.3 m shldr) |

### Rail/Metro Crossings in This Section
| Line | `lie` | Way Crossed | `(x, z)` | `dy` (way − line, m) | Skew (°) | Verdict |
|---|---|---|---|---:|---:|---|
| `megacorp_wendwater` | `under` | `row_-3_1` | `(-569, -4850)` | 6.06 | 86.5 | PASS (underground tunnel) |
| `megacorp_wendwater` | `under` | `row_-4_2` | `(-667, -6450)` | 6.05 | 86.5 | PASS (underground tunnel) |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `country_north_west` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
