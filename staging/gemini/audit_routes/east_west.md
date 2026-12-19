# Section Route Audit: `east_west` (`road`)

*Zero-sampling route audit of section `east_west` (`tools/map_sections.json`, kind `road`) on `base:region` at commit `7f0d9e065`. Every way, ramp, roundabout, grid street edge, earthworks ramp, and rail crossing in this section is enumerated and judged below.*

## 1. Section Scope & Existing Check Verdicts

- **Owned ways**: `13` (`25.06 km` total; `0.00 km` elevated deck)
- **Listed squares / Grid street edges**: `0` squares / `0` grid street edges
- **District looks present**: None (open country / road section)
- **Corner-rounding gate (`region.json:junctions.corners`)**: **OFF (`0`) — square 90° corners forced**
- **Earthworks ramps**: `0` | **Rail crossings**: `1`
- **`tools/check_section.py east_west --quick`**: exit `0` — `SECTION east_west: PASS (4 owed: K1, S2, D2, A1)`
- **`tools/ramp_ends.tscn` (`RAMPENDS`) gaps in section**: `20`
- **`tools/junction_shape.gd` (`JSHAPE R2`) faults in section**: `0`

## 2. Day Pictures (Staged in `views.json` — Pending Clear Machine per Rule 7)

> *Not yet captured: external `wt_sweep` headless Godot processes were running continuously on this machine during this session. Per Rule 7, windowed `tools/shots.gd` was not launched and no external Godot process was stopped. All views below are staged in [`views.json`](views.json) (midday `hour=11.5`, Mac Metal renderer).*

- Staged view `01_east_end_aerial` (`views.json`): East End aerial: 25° ramps, 480 m roundabout spacing, unbarricaded motorway stub (Metal)
- Staged view `02_east_end_ramp_driver` (`views.json`): East End driver's eye approaching 25° exit divergence without decel lane (Metal)
- Staged view `10_diamond_col3_ew_aerial` (`views.json`): `col_-3_1 × east_west` diamond aerial: 480 m termini spacing, 12.7° centerline ramps (Metal)
- Staged view `11_diamond_col3_ew_driver` (`views.json`): `col_-3_1 × east_west` driver's eye at ramp gore (Metal)

## 3. Findings

| ID | Route | `(x, z)` | Severity | Certainty | Summary |
|---|---|---|---|---|---|
| `east_west-01` | `east_west` | All along `east_west` (19.91 km) | `wrong` | `measured` | 1) **White left/inner edge line** (`ways_look |
| `east_west-02` | 12 interchange ramps on `east_west` | All 12 ramps owned by `east_west` | `blocks` | `measured` | 1) **Divergence/merge angles = `12 |
| `east_west-03` | `col_-3_1_to_east_west_1, col_-3_1_to_east_west_2, col_-4_2_to_east_west_1, col_-4_2_to_east_west_2, east_west_to_col_-3_1_1, east_west_to_col_-3_1_2` (+4 more) | Worst at `(-549, 227)` (`20` gaps across `10` ramps) | `blocks` | `measured` | Engine check `tools/ramp_ends |
| `east_west-04` | `east_west` East End + `col_6_2_to_east_west_1` & `east_west_to_col_6_2_1` | (9174..9950, -348..-398) — East End of `east_west` | `blocks` | `measured` | 1) East End ramps join `east_west` at **`25 |
| `east_west-05` | `quarry_line` over `east_west` | `1` elevated rail viaduct crossing(s) in `east_west` (min clearance `5.80 m`) | `minor` | `measured` | All `1` `quarry_line` crossings in `east_west` are grade-separated viaducts with **`5 |

### `east_west-01` — `east_west`
- **Place**: All along `east_west` (19.91 km) | **Kind**: Motorway (`kind=motorway`, 6 lanes, `speed=31 m/s` / 69.3 mph) | **Source**: `mods/base/ways/ways_look.json:4-27`, `core/ways.gd:54`, `mods/base/maps/region.json` (`ways[2]`)
- **What is wrong**: 1) **White left/inner edge line** (`ways_look.json:12`, `#e8e6df`) on a divided motorway — MUTCD mandates **SOLID YELLOW** left edge line. 2) Lane width `3.50 m` (`11.5 ft`, `core/ways.gd:54`) is below INDOT freeway standard **`3.66 m` (`12.0 ft`)**. 3) Zero overhead interchange EXIT guide signs (`MUTCD Part 2E`). 4) Max vertex bend `0.3°` (`0` bends >20°), min curve radius `7944.0 m`, max grade `3.21%`.
- **Reference**: MUTCD 11th Ed. §§3B.09 (yellow left edge line on divided highways), 2E (freeway exit guide signs) (https://mutcd.fhwa.dot.gov/); INDOT IDM Ch. 53 (12 ft freeway lanes, ≤4% grade).
- **Real Midwest examples**: 1) US 31 & E 161st St, Westfield IN (40.0228, -86.1355; OSM/IndianaMap 2024: diverge **2.9°–3.0°**, merge **4.4°**, termini spacing **213.3 m**); 2) Keystone Pkwy & E 116th/126th St, Carmel IN (39.9560/-86.1155 & 39.9708/-86.1155; OSM/IndianaMap 2024: diverge/merge **2.1°–5.5°**, teardrop spacing **104–176 m**); 3) I-70 & US 41 Exit 7, Terre Haute IN (39.4310, -87.4125; OSM/IndianaMap 2024: diamond ramps **261–394 m**, merge/diverge **4.3°–9.2°**).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Change `motorway.paint` inner line color in `mods/base/ways/ways_look.json:12` from `#e8e6df` to MUTCD yellow `#f2c12e`; support `lane_width: 3.66` per kind in `core/ways.gd`; add Part 2E overhead guide sign gantries upstream of every exit on `east_west`.
- **Picture**: Not taken yet — staged view `01_east_end_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `east_west-02` — 12 interchange ramps on `east_west`
- **Place**: All 12 ramps owned by `east_west` | **Kind**: Interchange ramps (`kind=ramp`) | **Source**: `tools/make_region.py:568, 2262-2405`, `mods/base/ways/ways_look.json:29-49, 545`
- **What is wrong**: 1) **Divergence/merge angles = `12.5°–29.9°`** (5× to 11× sharper than INDOT IDM Ch. 48 standard **`2°17′26″` / 2–5°**). 2) Every ramp branches from the motorway **centerline** with **0 m** deceleration/acceleration lane (INDOT Fig. 48-4 requires **168–187 m** decel & **433–494 m** accel at 70 mph). 3) Extreme ramp lengths **`260–459 m`** driven by oversized 480–700 m diamond termini spacing (vs MoDOT **244 m / 800 ft**). 4) Narrow single-lane width **`3.5 m`** (`6.5 m` paved total) vs INDOT **`4.88 m` (16 ft)** lane + `2.44 m` R / `1.22 m` L shoulders (`8.53 m` total). 5) **White paint on BOTH edges** (`ways_look.json:35`, missing **YELLOW** left edge line per MUTCD §3B.09) and **0 gore chevron markings** (`§3B.05`). 6) Max grade `3.95%` on `south_side_to_east_west_1`; sharpest radius `155.6 m` on `south_side_to_east_west_1`.
- **Reference**: INDOT IDM Ch. 48 (§48-4: 2°17′26″ diverge, 50:1 merge, Fig. 48-4 accel/decel lengths, 16 ft ramp lane + 8/4 ft shoulders); MoDOT EPG §234.2 (800 ft diamond spacing); TxDOT RDM §15.7.7; MUTCD 11th Ed. §§3B.05, 3B.07, 3B.09.
- **Real Midwest examples**: 1) US 31 & E 161st St, Westfield IN (40.0228, -86.1355; OSM/IndianaMap 2024: diverge **2.9°–3.0°**, merge **4.4°**, termini spacing **213.3 m**); 2) Keystone Pkwy & E 116th/126th St, Carmel IN (39.9560/-86.1155 & 39.9708/-86.1155; OSM/IndianaMap 2024: diverge/merge **2.1°–5.5°**, teardrop spacing **104–176 m**); 3) I-70 & US 41 Exit 7, Terre Haute IN (39.4310, -87.4125; OSM/IndianaMap 2024: diamond ramps **261–394 m**, merge/diverge **4.3°–9.2°**).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Replace `interchange()` in `tools/make_region.py:2262` with atomic Unit 1 (diamond) / Unit 2 (dogbone) / Unit 4–5 (taper & parallel terminals) builders; attach ramps to outer lane edges; widen ramp look in `ways_look.json` to 4.88 m lane + asymmetric 2.44/1.22 m shoulders with yellow left edge and gore chevrons.
- **Picture**: Not taken yet — staged view `02_east_end_ramp_driver` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `east_west-03` — `col_-3_1_to_east_west_1, col_-3_1_to_east_west_2, col_-4_2_to_east_west_1, col_-4_2_to_east_west_2, east_west_to_col_-3_1_1, east_west_to_col_-3_1_2` (+4 more)
- **Place**: Worst at `(-549, 227)` (`20` gaps across `10` ramps) | **Kind**: Ramp-to-road junction surfaces (`tools/ramp_ends.gd`) | **Source**: `tools/ramp_ends.gd`, `core/ways.gd`, `tools/make_region.py:2262`
- **What is wrong**: Engine check `tools/ramp_ends.tscn` (`RAMPENDS: FAIL`) measured **`20` unpaved/dark surface gaps** across `10` ramps in `east_west` (including `2` bare-grass runs where cars drive off pavement; longest gap **`28.2 m`** on `east_west_to_south_side_1` from `(-549.1, 227.1)` to `(-521.5, 233.2)`). Caused by acute centerline ramp joins producing clipped junction mouths (`mouth` 58–99 m > `reach` 37–65 m) and ungraded terrain.
- **Reference**: INDOT IDM Ch. 48 (continuous paved gore & graded embankment under ramp terminals); `tools/ramp_ends.gd` (0 gaps required).
- **Real Midwest examples**: 1) US 31 & E 161st St, Westfield IN (40.0228, -86.1355; OSM/IndianaMap 2024: diverge **2.9°–3.0°**, merge **4.4°**, termini spacing **213.3 m**); 2) Keystone Pkwy & E 116th/126th St, Carmel IN (39.9560/-86.1155 & 39.9708/-86.1155; OSM/IndianaMap 2024: diverge/merge **2.1°–5.5°**, teardrop spacing **104–176 m**); 3) I-70 & US 41 Exit 7, Terre Haute IN (39.4310, -87.4125; OSM/IndianaMap 2024: diamond ramps **261–394 m**, merge/diverge **4.3°–9.2°**).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Rebuilding ramps to Unit 1/2/4/5 (outer-edge 2.3°/50:1 terminals + earthwork grading prism under every interchange) eliminates all clipped junction mouths and bare-earth gaps.
- **Picture**: Not taken yet — staged view `01_east_end_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `east_west-04` — `east_west` East End + `col_6_2_to_east_west_1` & `east_west_to_col_6_2_1`
- **Place**: (9174..9950, -348..-398) — East End of `east_west` | **Kind**: Closed motorway terminus & half-interchange | **Source**: `tools/make_region.py:579-583, 2379-2399`, `mods/base/ways/ways_look.json:545`
- **What is wrong**: 1) East End ramps join `east_west` at **`25.0°`** (11× INDOT `2.29°` standard) and run **`448–463 m`** to roundabouts spaced **`480.0 m`** apart (3× Indiana dogbone spacing). 2) Unlike `west_cut.gd` on the west end, the closed east end stub east of `col_6_2` lacks MUTCD §6K.07 **Type 3 Barricades**, R11-2 `ROAD CLOSED` panels, crash attenuator, 256 m lane-closure taper (`L = WS`), and advance `FREEWAY ENDS 1 MILE` / `ALL TRAFFIC MUST EXIT` signing.
- **Reference**: MUTCD 11th Ed. §§6K.07 (Type 3 Barricades), 6B.08 (taper L=WS=840 ft @ 70 mph), 2E (EXIT ONLY); INDOT IDM Ch. 48.
- **Real Midwest examples**: 1) Keystone Pkwy & E 106th/116th/126th St, Carmel IN (teardrop spacing 104–176 m, 2.1°–5.7° ramps); 2) I-69 phased Indiana construction termini (full Type 3 barricade array + 840 ft taper); 3) `mods/base/ways/west_cut.gd` (shows game's own precedent for terminal barricades & signs).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Rebuild the East End to **Unit 6 + Unit 2** (`tools/make_region.py:2379`): pull the two roundabouts in to ~180 m spacing, rebuild ramps with 2.3°/50:1 outer-edge speed-change lanes, grade one plateau under both roundabouts, and add a full MUTCD §6K.07 Type 3 barricade & advance sign package.
- **Picture**: Not taken yet — staged view `01_east_end_aerial` in [`views.json`](views.json) (blocked by external `wt_sweep` Godot per Rule 7)

### `east_west-05` — `quarry_line` over `east_west`
- **Place**: `1` elevated rail viaduct crossing(s) in `east_west` (min clearance `5.80 m`) | **Kind**: Grade-separated rail/metro bridge crossings (`lie=deck`) | **Source**: `mods/base/maps/region.json` (`lines`), `tools/make_region.py:1469` (`quarry_line`)
- **What is wrong**: All `1` `quarry_line` crossings in `east_west` are grade-separated viaducts with **`5.80 m`** vertical clearance (PASS vs INDOT `5.03 m` interstate / `4.42 m` road clearance; 0 at-grade rail crossings exist on `base:region`). However, `1` crossing(s) skew as acutely as **`16.2°`** (`quarry_line` over `east_west` at `(1716, 94)`), creating long dark underpasses without W12-2 vertical clearance signs or pier crash protection (`AASHTO LRFD` / INDOT).
- **Reference**: INDOT IDM Ch. 53 (vertical clearance 16.5 ft interstate / 14.5 ft road, 23 ft over rail); MUTCD 11th Ed. §§2C.27 (W12-2 Low/Vertical Clearance), Part 8 (rail crossings).
- **Real Midwest examples**: 1) CSX / I-70 & US 41 rail overpasses, Terre Haute IN (39.465, -87.410; IndianaMap: signed vertical clearance & pier crash barriers); 2) Norfolk Southern rail viaducts, Battle Creek MI (42.320, -85.182; NAIP); 3) Nickel Plate / Monon bridges, Hamilton County IN.
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Add W12-2 vertical-clearance plaques and concrete pier crash barriers at `quarry_line` viaduct spans over highways/country roads in `core/lines.gd`.

## 4. Verbatim Engine Faults Placed in This Section

### `tools/ramp_ends.tscn` (`20` gaps)
```text
RAMPENDS gap col_-3_1_to_east_west_1 from (-4847.4, 639.3) to (-4841.7, 622.3), 18.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap col_-3_1_to_east_west_1 from (-4586.5, 417.1) to (-4562.3, 409.6), 25.3 m: dark middle, dark left edge, dark right edge
RAMPENDS gap col_-3_1_to_east_west_2 from (-4852.6, 174.5) to (-4858.3, 191.5), 18.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap col_-3_1_to_east_west_2 from (-5113.1, 396.3) to (-5137.3, 403.9), 25.3 m: dark middle, dark left edge, dark right edge
RAMPENDS gap east_west_to_col_-3_1_1 from (-4562.4, 381.3) to (-4588.1, 375.4), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_west_to_col_-3_1_1 from (-4841.6, 192.4) to (-4847.5, 174.4), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap east_west_to_col_-3_1_2 from (-5137.6, 432.2) to (-5111.9, 438.1), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_west_to_col_-3_1_2 from (-4858.4, 621.4) to (-4852.5, 639.4), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap col_-4_2_to_east_west_1 from (-6447.6, 697.7) to (-6441.6, 679.3), 19.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap col_-4_2_to_east_west_1 from (-6187.7, 477.2) to (-6162.4, 469.7), 26.4 m: dark middle, dark left edge, dark right edge
RAMPENDS gap col_-4_2_to_east_west_2 from (-6452.4, 232.9) to (-6458.4, 251.3), 19.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap col_-4_2_to_east_west_2 from (-6712.3, 453.2) to (-6737.6, 460.7), 26.4 m: dark middle, dark left edge, dark right edge
RAMPENDS gap east_west_to_col_-4_2_1 from (-6161.9, 441.3) to (-6187.6, 435.4), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_west_to_col_-4_2_1 from (-6441.6, 250.8) to (-6447.5, 232.9), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap east_west_to_col_-4_2_2 from (-6737.6, 489.1) to (-6711.9, 495.1), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_west_to_col_-4_2_2 from (-6458.4, 679.8) to (-6452.5, 697.7), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap east_west_to_south_side_1 from (-549.1, 227.1) to (-521.5, 233.2), 28.2 m: dark right edge, dark middle, dark left edge, bare right edge
RAMPENDS gap east_west_to_south_side_1 from (-259.8, 353.3) to (-253.3, 357.8), 7.9 m: dark middle, dark left edge, dark right edge
RAMPENDS gap south_side_to_east_west_1 from (-246.6, 357.2) to (-240.1, 351.8), 8.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap south_side_to_east_west_1 from (-116.7, 216.9) to (-98.9, 204.4), 21.8 m: bare middle, bare left edge, bare right edge, dark left edge, dark middle, dark right edge
```

## 5. Complete Zero-Sampling Route Table for This Section

| Idx | Way Name | Kind | Look | Lanes | Paved W (m) | Length (m) | Deck (m) | Max Grade (%) | Max Bend (°) | Min R (m) | `RAMPENDS` Gaps | Verdict |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | `east_west` | `motorway` | `motorway` | 6 | 31.0 | 19906.4 | 0.0 | 3.21 | 0.3 | 7944.0 | 0 | **WRONG** (white L edge/3.5 m lane) |
| 87 | `col_-3_1_to_east_west_1` | `ramp` | `ramp` | 1 | 6.5 | 458.6 | 0.0 | 0.48 | 14.9 | 251.7 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 88 | `col_-3_1_to_east_west_2` | `ramp` | `ramp` | 1 | 6.5 | 458.5 | 0.0 | 0.43 | 14.9 | 251.7 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 89 | `east_west_to_col_-3_1_1` | `ramp` | `ramp` | 1 | 6.5 | 445.4 | 0.0 | 0.49 | 14.4 | 222.2 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 90 | `east_west_to_col_-3_1_2` | `ramp` | `ramp` | 1 | 6.5 | 445.6 | 0.0 | 0.54 | 14.3 | 223.5 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 91 | `col_-4_2_to_east_west_1` | `ramp` | `ramp` | 1 | 6.5 | 457.9 | 0.0 | 0.54 | 13.4 | 245.5 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 92 | `col_-4_2_to_east_west_2` | `ramp` | `ramp` | 1 | 6.5 | 457.8 | 0.0 | 0.63 | 13.5 | 243.8 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 93 | `east_west_to_col_-4_2_1` | `ramp` | `ramp` | 1 | 6.5 | 446.4 | 0.0 | 0.81 | 14.4 | 222.0 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 94 | `east_west_to_col_-4_2_2` | `ramp` | `ramp` | 1 | 6.5 | 446.5 | 0.0 | 0.63 | 14.2 | 225.7 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 95 | `col_6_2_to_east_west_1` | `ramp` | `ramp_roundabout` | 1 | 6.5 | 457.6 | 0.0 | 0.20 | 14.5 | 201.7 | 0 | **BLOCKS** (angle/0 decel) |
| 96 | `east_west_to_col_6_2_1` | `ramp` | `ramp_roundabout` | 1 | 6.5 | 427.7 | 0.0 | 0.31 | 14.3 | 214.7 | 0 | **BLOCKS** (angle/0 decel) |
| 147 | `east_west_to_south_side_1` | `ramp` | `ramp` | 1 | 6.5 | 391.4 | 0.0 | 2.78 | 3.5 | 646.0 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |
| 148 | `south_side_to_east_west_1` | `ramp` | `ramp` | 1 | 6.5 | 260.3 | 0.0 | 3.95 | 13.7 | 155.6 | 2 | **BLOCKS** (angle/0 decel/2 gaps) |

### Rail/Metro Crossings in This Section
| Line | `lie` | Way Crossed | `(x, z)` | `dy` (way − line, m) | Skew (°) | Verdict |
|---|---|---|---|---:|---:|---|
| `quarry_line` | `deck` | `east_west` | `(1716, 94)` | -6.40 | 16.2 | PASS clearance (5.80 m); minor signing |

## What We Did Not Check
- Full live-traffic physics driving through every single individual square of `east_west` (headless engine checks `rampends`, `jshape`, `walknet_region`, `kerbs`, `pavewalk`, `footways`, `eastend`, `cutmouth` plus deterministic Python geometry across 100% of `ways` and squares were executed; see [`existing_checks.md`](existing_checks.md)).
- `check_section.py` items `K1`, `S2`, `D2`, `A1` are currently marked `OWED` by the project's own checker (not yet implemented in `tools/check_section.py`).
- Nighttime retroreflectivity and luminaire illuminance uniformity (lux/foot-candle photometrics) along roads in this section.
