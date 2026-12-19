# Standard Route & Interchange Units (`units.md`)

*Construction-ready blueprints for rebuilding Open City's roads, interchanges, roundabouts, intersections, crossings, driveways, and greenways as modular generator units (`tools/make_region.py`, `core/ways.gd`, `core/junctions.gd`, `mods/base/ways/ways_look.json`). Every unit includes a scaled SVG drawing, a fully cited dimension table (MUTCD 11th Edition, INDOT Indiana Design Manual, MoDOT EPG, TxDOT RDM, NCHRP Report 1043, US Access Board PROWAG 36 CFR Part 1190, FHWA Bikeway Selection Guide, 2010 ADA Standards), real Midwest benchmarks, a generator function contract, and the exact list of `base:region` sites that should be rebuilt to it.*

---

## Unit 1 — Standard Diamond Interchange

![Standard Diamond Interchange](units/unit_01_diamond.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Mainline design speed | 113 km/h (31 m/s) | 70 mph | INDOT IDM Ch. 48 / 53 | I-70 Terre Haute (65 mph), US 31 Hamilton Co. |
| Mainline lane width | 3.66 m | 12 ft | INDOT IDM Ch. 53 | I-70 & US 41 Exit 7 (12 ft) |
| Mainline shoulders (R / L) | 3.05 m / 1.22–3.05 m | 10 ft / 4–10 ft | INDOT IDM Ch. 53 | I-70 Exit 7, US 31 |
| Exit divergence angle | **2.29° (2°17′26″)** | 20:1–30:1 taper | INDOT IDM Ch. 48 (§48-4) | US 31 & 161st St: **2.9°–3.0°**; Keystone 116th: **2.1°–2.8°** |
| Entrance merge taper | **1.15° (50:1)** | 50:1 (70:1 trucks) | INDOT IDM Ch. 48 (§48-4) | US 31 & 161st St: **4.4°**; Keystone 106th–136th: **2.4°–4.7°** |
| Deceleration lane length ($L_d$) | **168–187 m** | 550–615 ft | TxDOT RDM §15.7.7 / INDOT Fig. 48-4 | I-70 Exit 7 ramps: 261–394 m total |
| Acceleration lane length ($L_a$) | **433–494 m** (0–30 mph start) | 1,420–1,620 ft | AASHTO / INDOT Fig. 48-4 (70 mph) | US 31 & 161st St ramps: 412–566 m total incl. taper |
| Single-lane ramp traveled way | **4.88 m** | 16 ft | INDOT IDM Ch. 48 | WB-67 off-tracking width |
| Ramp shoulders (R / L) | **2.44 m / 1.22 m** | 8 ft / 4 ft | INDOT IDM Ch. 48 (28 ft / 8.53 m total) | Indiana interstate standard |
| Ramp termini spacing on crossroad | **244 m** (122–244 m urban) | **800 ft** (400–800 ft) | MoDOT EPG §234.2 | US 31 & 161st St: **213.3 m** (vs game **480.0 m**) |
| Ramp vertical grade | ≤ 4–5% (max 6% down) | ≤ 4–5% | INDOT IDM Ch. 48 (upsize $L_a$ > 3%) | Terrain must be graded under every ramp |
| Vertical clearance over motorway | **≥ 5.03 m** (incl. 150 mm overlay) | **16.5 ft** (16.0 ft min) | INDOT IDM Ch. 53 / 56 | Game bridges currently 5.88–5.91 m (PASS) |
| Edge lines & gore markings | Left **YELLOW**, Right **WHITE**, gore chevrons | 6 in (150 mm) | MUTCD 11th Ed. §§3B.05, 3B.07, 3B.09 | All INDOT interchanges |
| Signing | Overhead EXIT guide + W13-2 advisory + R5-1A Wrong Way | Part 2E / 2B | MUTCD 11th Ed. §§2E.30–36, 2B.41 | All INDOT diamonds |

**Generator Contract (`tools/make_region.py` -> `build_diamond_unit(motorway, crossroad, crossing_xy, ...)`):**
Build the entire interchange as **one single atomic unit** (4 ramps + gore wedges + speed-change lanes + crossroad widening + bridge + earthwork grading pad). Attach every ramp to the motorway's **outer lane edge** (`±(median/2 + lanes/2 * 3.66)`), NEVER the centerline; enforce `2.3°` exit / `50:1` merge; grade an earthwork prism under all 4 ramps to eliminate `ramp_ends.gd` terrain drops.

**Game Sites to Rebuild to Unit 1 (6 conventional diamonds + 2 ring-country interchanges):**
1. `col_-3_1 × east_west` (`east_west`, `(-4850, 412)`)
2. `col_-4_2 × east_west` (`east_west`, `(-6450, 500)`)
3. `north_south × row_-3_1` (`north_south`, `(548, -4850)`)
4. `north_south × row_-5_1` (`north_south`, `(653, -8050)`)
5. `north_south × row_3_1` (`north_south`, `(327, 4750)`)
6. `north_south × row_5_2` (`north_south`, `(342, 7950)`)
7. `old_highway × ring` (`ring`, `(-1840, -2898)`) — or Unit 2 dogbone
8. `lake_road × ring` (`ring`, `(2345, -2162)`) — or Unit 2 dogbone (currently 700 m termini spacing!)

---

## Unit 2 — Roundabout / Dogbone ("Figure-8") Interchange (Indiana Standard)

![Roundabout Dogbone Interchange](units/unit_02_dogbone.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Roundabout center-to-center spacing | **150–185 m** (tight 110–180 m) | 490–605 ft | NCHRP Report 1043 / INDOT | Carmel Keystone Pkwy 106th–136th: **104–176 m**; US 31 & 161st: **213 m** |
| Inscribed Circle Diameter (ICD) | **40.0 m** (36–46 m) | **131 ft** (118–150 ft) | NCHRP Report 1043 (single-lane) | Carmel 126th/Keystone: **33.9 m**; Lebanon I-65/SR 32: **39.0 m** |
| Circulatory roadway width | **5.5 m** | **18 ft** (14–20 ft) | NCHRP Report 1043 | Carmel single-lane roundabouts (16–18 ft) |
| Mountable concrete truck apron | **3.0 m** wide, 50–75 mm curb | **10 ft** wide, 2–3 in curb | NCHRP Report 1043 (WB-67 swept path) | Keystone Pkwy teardrops (colored stamped concrete) |
| Ramp terminal angles on motorway | **2.29° exit / 50:1 merge** | 25:1 / 50:1 | INDOT IDM Ch. 48 | Keystone Pkwy 106th–136th: **2.1°–5.7°** |
| Ramp-to-roundabout entry radius | **18–25 m** | 60–82 ft | NCHRP Report 1043 | Tangential flare with deflection |
| Ramp-to-roundabout exit radius | **20–30 m** | 65–100 ft | NCHRP Report 1043 | Smooth tangent exit onto on-ramp |
| Crossroad bridge deck width | **≥ 15.0 m** (2 lanes + 3.6 m path + 1.8 m walk) | 49 ft | INDOT IDM / FHWA Bike Guide | Keystone Pkwy bridges carry multi-use paths |
| Terrain grading under whole unit | Graded ≤ 2% across both ICDs | ≤ 2% | NCHRP Report 1043 | Eliminates floating/buried ring segments |
| Yield markings & splitter islands | Shark's teeth + raised islands | MUTCD Ch. 3D | MUTCD 11th Ed. §§3D.01–3D.07 | All Carmel & US 31 interchanges |

**Generator Contract (`build_dogbone_interchange(motorway, crossroad, crossing_xy, ...)`):**
Emit ONE earthwork grading plateau covering both roundabouts + bridge approaches, two circular ways with **≥ 32 vertices** (chord ≤ 3.5 m, vertex bend ≤ 11.25° — eliminating the 16-sided 22.7° polygon!), explicit truck-apron mesh + raised splitter islands, and ramps built with Unit 4/5 motorway terminals. Update `core/ways.gd` so roundabouts are NOT excluded from junction rendering by `BEND_SHORT = 40.0`.

**Game Sites to Rebuild to Unit 2:**
1. **East End (`col_6_2_bridge × east_west`, `(9550, -372)`)** — combined with Unit 6 closure (pull `roundabout_east_end_north` & `_south` from 480 m apart in to ~180 m apart!).
2. **`north_south × row_3_1`** (Walaby's Road Stop exit) — high-volume commercial exit ideal for dogbone roundabouts.
3. **`lake_road × ring`** (Damhead corridor — aligns with `docs/towns/damhead.md` roundabout policy).
4. **`quarry_road × ring`** (upgrade from 2-ramp half-interchange to full access or dogbone).

---

## Unit 3 — Single-Lane Roundabout

![Single-Lane Roundabout](units/unit_03_roundabout.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Inscribed Circle Diameter (ICD) | **40.0 m** (range 32–46 m) | **131 ft** (105–150 ft) | NCHRP Report 1043 | Rangeline/126th W: **34.8 m**; Lebanon SR 32: **39.0 m**; Towne/116th: **24.8 m** |
| Circulatory roadway width | **5.5 m** | **18 ft** (14–20 ft) | NCHRP Report 1043 | Carmel single-lane standard (16–18 ft) |
| Truck apron width / curb | **3.0 m** / 50–75 mm sloped | **10 ft** / 2–3 in | NCHRP Report 1043 | Contrasting concrete/paver ring for WB-67 |
| Central island diameter | **23.0 m** | **75 ft** | Derived (`ICD - 2*(5.5+3.0)`) | Landscaped dome blocking sight across center |
| Entry / Exit curb radii | **18–25 m** / **20–30 m** | 60–82 ft / 65–100 ft | NCHRP Report 1043 | Fastest path speed ≤ 32 km/h (20 mph) |
| Splitter island length & refuge width | **≥ 15 m** long, **≥ 1.83 m** (2.0 m) refuge | ≥ 50 ft long, ≥ 6 ft refuge | NCHRP Report 1043 / PROWAG R302.2.1 | Every Carmel approach |
| Crosswalk setback from ICD | **6.1 m** (1 car length) | **20 ft** | NCHRP Report 1043 / PROWAG R306 | Keeps queued car off crosswalk |
| Markings & signs | Shark's teeth (`3B.19`), R1-2 YIELD, R6-4 chevron, W2-6 | Part 2B/2C/3D | MUTCD 11th Ed. Ch. 3D | All Indiana roundabouts |
| Vertex tessellation in game | **≥ 32 vertices** (≤ 11.25° bend) | — | `core/ways.gd` (`SHARPEST = 20°`) | Game currently uses 16 verts (22.7° bend!) |

**Game Sites to Rebuild to Unit 3:**
1. `roundabout_east_end_north` (`(9550, -612)`) & `roundabout_east_end_south` (`(9550, -132)`) — fix width (4.1 m -> 5.5 m + 3.0 m apron), tessellation (16 -> 36 verts), splitter islands, markings, lighting.
2. `lake_road` 5-arm arrival in Damhead (`(7950, -4850)`, `docs/towns/damhead.md` §3).
3. Downtown `circle` (`(-250, -450)`) — keep historic 132 m ICD civic plaza, add MUTCD Ch. 3D yield lines, lane-use arrows, splitter refuges, and fix `BEND_SHORT` junction drawing.

---

## Unit 4 — Exit Ramp Terminal (Taper & Parallel Types)

![Exit Ramp Terminals](units/unit_04_exit_terminal.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Divergence angle (Taper type) | **2.29° (2°17′26″)** | 20:1–30:1 | INDOT IDM Ch. 48 (§48-4) | US 31 & 161st St: **2.9°–3.0°**; Keystone 116th: **2.8°** |
| Deceleration length ($L_d$, 70 -> 30–50 mph) | **168–187 m** | **550–615 ft** | TxDOT RDM §15.7.7 / INDOT Fig. 48-4 | I-70 Terre Haute Exit 7 / US 31 |
| Parallel-type entry taper | **91.4 m** | **300 ft** | INDOT IDM Ch. 48 / TxDOT §15.7.7 | Used on curved/high-volume mainlines |
| Gore neutral area & physical nose offset | **≥ 6.7 m** paved nose width | **22 ft** | INDOT IDM Ch. 48 / MUTCD 3B.05 | Striped white chevrons + W12-1 / OM3-C |
| Ramp lane + shoulders | **4.88 m** lane + **2.44 m** R + **1.22 m** L | 16 ft + 8 ft + 4 ft | INDOT IDM Ch. 48 | 8.53 m total paved width (vs game 6.5 m) |
| Markings | Dotted white exit line + **YELLOW** left edge + **WHITE** right edge | 6–8 in | MUTCD 11th Ed. §§3B.07, 3B.09 | Game currently puts white on both edges |

**Game Sites to Rebuild to Unit 4:** **All 30 freeway exit ramps** across all 15 interchanges (`ring`, `north_south`, `east_west`).

---

## Unit 5 — Entrance Ramp Terminal (Parallel & Taper Types)

![Entrance Ramp Terminals](units/unit_05_entrance_terminal.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Acceleration length ($L_a$, 70 mph mainline) | **433–494 m** (30 mph to 0 mph start) | **1,420–1,620 ft** | AASHTO / INDOT IDM Fig. 48-4 | US 31 & 161st St merge ramps: **494–566 m** |
| Merge taper (Parallel type) | **183 m (50:1)**; 256 m (70:1 trucks) | **600 ft** min | INDOT IDM Ch. 48 (§48-4) | Keystone Pkwy 106th–136th: **2.1°–4.7°** |
| Grade adjustment | Multiply $L_a$ by 1.3–1.6 if upgrade > 3% | > 3% grade | INDOT IDM Ch. 48 (§48-4) | Critical on `north_south_x_ring_2` (5.55% grade!) |
| Ramp lane + shoulders | **4.88 m** lane + **2.44 m** R + **1.22 m** L | 16 ft + 8 ft + 4 ft | INDOT IDM Ch. 48 | Same cross section as Unit 4 |
| Markings | **YELLOW** left edge, **WHITE** right edge, dotted merge line | 6–8 in | MUTCD 11th Ed. §§3B.07, 3B.09 | Plus W4-1 Merge warning sign |

**Game Sites to Rebuild to Unit 5:** **All 30 freeway entrance ramps** across all 15 interchanges (`ring`, `north_south`, `east_west`).

---

## Unit 6 — Closed Motorway End (East End T-Cut Case)

![Closed Motorway End](units/unit_06_closed_end.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Advance warning sequence | 1.6 km (`FREEWAY ENDS 1 MILE`), 800 m (`ALL TRAFFIC MUST EXIT`), 300 m (`EXIT ONLY`) | 1 mi / 0.5 mi / 1000 ft | MUTCD 11th Ed. §§2C, 2E, 6C | I-69 / US 31 phased construction termini |
| Merging / shifting closure taper | **$L = W \cdot S$ = 256 m** (for 12 ft lane @ 70 mph) | **840 ft** | MUTCD 11th Ed. §6B.08 / Table 6B-4 | Standard INDOT interstate lane drop |
| Terminal closure barrier | Full-width **Type 3 Barricades** (3 alternating 45° orange/white rails) + R11-2 `ROAD CLOSED` + Type B warning lights + crash attenuator | ≥ 4 ft rail width each | MUTCD 11th Ed. §6K.07 | Compare with `mods/base/ways/west_cut.gd` (has barricades & signs; East End does NOT!) |
| Kept ramps | 1 EB Exit (Unit 4) -> South Roundabout; 1 WB Entrance (Unit 5) <- North Roundabout | 2.3° / 50:1 | INDOT IDM Ch. 48 + Unit 2 | Replaces 25.0° East End ramps |

**Game Sites to Rebuild to Unit 6:**
1. **`east_west` East End (`(9174..9950, -348..-398)`)** — rebuild ramps (`col_6_2_to_east_west_1`, `east_west_to_col_6_2_1`) + roundabouts + full Type 3 barricade & advance signing package.
2. **`east_west` West Cut (`mods/base/ways/west_cut.gd`, `x = -10050..-9750`)** — align barricade stripes to MUTCD §6K.07 orange/white (currently red/white) and add advance `EXIT ONLY` signing before the last westbound exit.

---

## Unit 7 — Signalized Urban Four-Way Intersection

![Signalized 4-Way](units/unit_07_signalized_4way.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Travel lane width | **3.35–3.66 m** | 11–12 ft | INDOT IDM Ch. 53 | Battle Creek Michigan Ave & Terre Haute Wabash Ave (11–12 ft) |
| Curb return radius | **7.5–9.0 m** (arterial), **4.5–6.0 m** (local) | 25–30 ft / 15–20 ft | INDOT IDM Ch. 46 | Replaces `0.0 m` square corners across 99.94% of map! |
| Curb height | **0.15 m** (max 0.18 m historic) | 6 in | INDOT Standard Drawings | Replaces 0.22 m Oxgate step |
| Sidewalk clear width | **≥ 1.52 m** (1.22 m abs min) | **5 ft** (4 ft min) | PROWAG 36 CFR 1190 §R302.2 | Battle Creek & Terre Haute downtown: ≥ 5 ft |
| Curb ramps (2 per corner) | **≤ 8.33% (1:12)** running slope, ≤ 2% cross slope, **1.22 × 1.22 m** landing | 1:12 max, 4×4 ft landing | PROWAG §R304 | Currently **0 curb ramps** anywhere in game |
| Detectable Warning Surface (DWS) | **0.61 m** deep × full ramp width, contrasting truncated domes | **24 in** deep | PROWAG §R305.1–2 | Currently **0 DWS** anywhere in game |
| Crosswalk width & pattern | **3.05 m** wide (1.83 m min), continental bars 0.30–0.61 m | **10 ft** (6 ft min), 12–24 in bars | MUTCD 11th Ed. Ch. 3C (§3C.03) | Game uses 2.6 m depth, 0.70 m bars |
| Stop bar width & setback | **0.45 m** white, **≥ 1.22 m (1.5 m)** ahead of crosswalk | 18 in wide, ≥ 4 ft setback | MUTCD 11th Ed. §3B.19 | Game uses 1.0 m setback (`4.3 - 3.3 = 1.0 m`) |
| Signal clearance timing | Yellow **3.5–4.5 s**, all-red **1.0–2.0 s** | ITE / MUTCD §4F | MUTCD 11th Ed. Part 4 | Game `traffic_lights`: amber 3.0 s, gap 1.5 s (short amber for 12 m/s / 27 mph -> borderline; OK at ≤25 mph, short on 16 m/s avenues!) |

**Game Sites to Rebuild to Unit 7:** Every signalized avenue and main-road intersection in `start`, `centre`, `plat`, `north`, `north_east`, `east`, `south`, `west`, and Oxgate crossroads (`col_-4_2 × row_5_1`). Remove the `corners_gate()` rollout lock in `tools/make_region.py:1018`.

---

## Unit 8 — Stop-Controlled Country Crossroads

![Country Crossroads](units/unit_08_country_crossroads.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Travel lane width | **3.35–3.66 m** | 11–12 ft | INDOT IDM Ch. 53 / 55 | Indiana county mile roads (11–12 ft) |
| Paved shoulder width | **1.22–1.83 m** (0.61 m abs min) | **4–6 ft** (2 ft min) | INDOT IDM Ch. 53 | Game `country` uses **0.30 m (1.0 ft)**! |
| Centerline color & pattern | **YELLOW** (dashed 3.05 m / 9.14 m; double yellow no-passing at approach) | 4–6 in yellow | MUTCD 11th Ed. §3B.01 | Game `country` uses **WHITE (`#dedad0`)**! |
| Edge lines | Solid **WHITE**, 150 mm | 6 in white | MUTCD 11th Ed. §3B.09 | Game uses 0.10 m (4 in) faint edge |
| Corner radius | **10.5–15.0 m** (for farm equipment & WB-67) | 35–50 ft | INDOT IDM Ch. 46 | Game forces **0.0 m** via corner gate |
| Traffic control | **R1-1 STOP** (750–900 mm) + **W3-1 Stop Ahead** + 0.45 m stop bar | MUTCD Part 2B/2C | MUTCD 11th Ed. §§2B.04, 2C.36, 3B.19 | Game uses UK dashed `give_way` lines |
| Intersection Sight Distance (ISD) | **≥ 186 m** left/right (at 55 mph / 24.6 m/s) | **610 ft** | INDOT IDM Ch. 46 (AASHTO Case B1) | Clear hedges/fencerows in sight triangle |

**Game Sites to Rebuild to Unit 8:** All **68 rural `country` ways** (`col_*`, `row_*`, `lake_road`, `quarry_road`, `old_highway`, town links) across `inside_ring`, `country_north_west`, `country_north_east`, `country_south_east`, `country_south_west`, `stanehollow`, `oxgate`, `mill`.

---

## Unit 9 — Marked Mid-Block Crossing with Curb Ramps & Refuge Island

![Mid-Block Crossing](units/unit_09_midblock_crossing.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Crosswalk width & pattern | **3.05 m** wide, high-vis continental bars 0.45–0.61 m | 10 ft wide, 18–24 in bars | MUTCD 11th Ed. Ch. 3C (§3C.03) | Carmel Main St & Battle Creek Michigan Ave |
| Refuge island width (4+ lanes) | **≥ 1.83 m** (2.0 m preferred) | **≥ 6 ft** | PROWAG §R302.2.1 / FHWA STEP | Multi-lane arterials & boulevards |
| Curb ramp slope & landing | **≤ 8.33% (1:12)**, **1.22 × 1.22 m** top landing, ≤ 2% x-slope | 1:12 max, 4×4 ft | PROWAG §R304 | Missing on all game crosswalks |
| Detectable Warning Surface | **0.61 m** truncated domes at both curbs + refuge edges | 24 in | PROWAG §R305 | Missing on all game crosswalks |
| Advance Yield Line (shark's teeth) | **6.1–15.2 m** ahead of crosswalk + **R1-5** `YIELD HERE` sign | **20–50 ft** | MUTCD 11th Ed. §3B.19 | Prevents multiple-threat crashes |
| Beacon / Warning Sign | **W11-2** fluorescent yellow-green + **RRFB** on arterials | Part 2C / 4L | MUTCD 11th Ed. §§2C.54, 4L | Carmel & Terre Haute mid-block crossings |

**Game Sites to Rebuild to Unit 9:**
1. `walabys_crossing.json` (add refuge island, R1-5 yield markings, sidewalk links).
2. `north_station.gd` crosswalk (`x=806, z=317` local — add curb ramps, DWS, W11-2 sign).
3. `damhead_promenade.tscn` & Damhead Civic Campus crossing (`docs/towns/damhead.md`).
4. Downtown avenues (`avenue_north`, `avenue_south`, `avenue_east`, `avenue_west`, `ditch_walk`) & Oxgate strip crossings.

---

## Unit 10 — Commercial Driveway & Parking-Lot Entrance

![Driveway & Parking Lot](units/unit_10_driveway_parking.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Driveway throat width | **7.32–9.14 m** (2-way commercial), **3.66–6.10 m** (residential) | **24–30 ft** / 12–20 ft | INDOT Driveway Permit Manual | Oxgate Crossroads (`8.0 m` — PASS) |
| Curb return radius | **6.0–9.0 m** commercial (3.0–4.5 m residential) | 20–30 ft / 10–15 ft | INDOT Driveway Manual | Eliminates tire-hopping square curbs |
| Apron running grade | **≤ 8%** commercial (**≤ 12%** residential max) | ≤ 8% / 12% | INDOT / AASHTO | Fixes `damhead_promenade.tscn` **30.0% aprons**! |
| Continuous sidewalk cross slope | **≤ 2.0%** carried continuously across driveway | ≤ 2% | PROWAG §R302.5 | Keeps wheelchairs level across every apron |
| Standard 90° parking stall | **2.75 m × 5.49 m** | **9 ft × 18 ft** | ITE / Municipal Standards | Oxgate (`2.7×5.4 m`), Mall (`2.8 m`), Walaby's (`3.0×5.6 m`) |
| Two-way 90° drive aisle | **≥ 7.32 m** | **24 ft** | ITE / Municipal Standards | Fixes Oxgate `AISLE_C = 6.5 m` (21.3 ft) |
| ADA accessible stalls | **2.44 m** stall + **1.52 m** (car) / **2.44 m** (van) striped aisle + R7-8 sign | 8 ft + 5/8 ft aisle | 2010 ADA Standards §502 | **0 exist anywhere in game** (add to all 105 parking blocks!) |

**Game Sites to Rebuild to Unit 10:** `damhead_promenade.tscn` (5 driveways at 30% grade!), `walabys_parking.json`/`walabys_forecourt.tscn`, `oxgate_strip_3e.tscn` (Gully's & all Oxgate strip/hospital lots), `police_station.tscn`, `omni_mart_quarry_road.tscn`, `mall.tscn`, `motel.tscn`, `car_dealer.tscn`, `north_station.gd` 18-space gallery, and all residential driveways.

---

## Unit 11 — Shared-Use Path / Greenway Road Crossing

![Shared-Use Path Crossing](units/unit_11_shared_use_crossing.svg)

| Parameter | Metric | Imperial | Standard Citation | Real Midwest Benchmark |
|---|---|---|---|---|
| Path paved width | **3.66 m** high-volume (**3.05 m** min) | **12 ft** (10 ft min) | FHWA Bikeway Selection Guide / AASHTO Bike Guide | Monon Trail Carmel: **10–14 ft** (3.0–4.3 m) |
| Graded shoulders | **≥ 0.61 m** each side (0.91 m desirable) | ≥ 2 ft | AASHTO Bike Guide | Clear of poles/trees |
| Crossing skew angle | **90°** preferred (**≥ 60°** min) | 90° (60° min) | FHWA / MUTCD Part 9 | Prevents wheel drop & improves sight |
| Crossing pavement marking | **3.66 m** continental crosswalk + **green conflict pavement** | MUTCD §9E.02 | MUTCD 11th Ed. Part 9 (§§9E.02, 3C) | Monon Greenway crossings in Carmel |
| Curb transition & DWS | Full path-width flush transition (≤ 5%) + **0.61 m** DWS domes; **NO center bollard** unless offset/marked | 24 in DWS | PROWAG §§R304, R305 / FHWA | Prevents cyclist collisions |
| Signing & yield control | Road: **W11-15** + **W16-7P** + **RRFB** + shark's teeth (`≥6.1 m`); Path: **R1-1 / R1-2** | Part 2C / 9B | MUTCD 11th Ed. §§9B.03, 9B.18 | Monon Trail & Main St / 116th St, Carmel IN |

**Game Sites to Build / Rebuild to Unit 11:**
- **New greenways & bike lanes needed** (currently **0.0 km exist in-game**!):
  1. **Damhead Rail-Trail & Greenway Loop** (`docs/towns/damhead.md` §2 — 2.5 km loop, 2 mile-road crossings).
  2. **Oxgate Canal Trail & Riverfront Walk** (`docs/towns/oxgate.md` item 9 — north side to riverside park).
  3. **The Branches Riverwalk & Damhead Promenade Trail** (`damhead_promenade` + `branches_w1` LakeWalk).
  4. **North Arrivals Footpath** (`north_station.gd` 420 m × 2.0 m path -> widen to 3.0 m shared-use path where it meets The Plat).
  5. **City Avenues** (`avenue_north/south/east/west`, `ditch_walk`) — add **1.52–1.83 m (5–6 ft)** buffered bike lanes (`MUTCD 11th Ed. §9E.01`).

---

## What We Did Not Check
- Structural bridge girder depth, reinforcement, and foundation bearing calculations (out of scope for geometric/MUTCD route audit; vertical clearance uses the game's `core/ways.gd` `DECK_THICK = 0.6 m`).
- Signal controller phasing/timing optimization under live traffic volume (game uses fixed global `green=12s, amber=3s, gap=1.5s` in `region.json`).
