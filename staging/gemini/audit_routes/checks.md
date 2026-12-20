# Route Audit Findings → Executable Checks (`checks.md`)

- **Checked against `main`:** `16957495e` / `a40619f61` (re-run 2026-12-20 14:35; Windows 596 / item `660` East End landed at `a71a1577b`, Iteration 742 / `713` at `a32ffc2cf`, Iteration 752 / `730` at `b62d2659a`; all 14 catalogued checks now implemented as runnable Python in [`../checks/`](../checks/))
- **Scope:** All **`15 blocks`** and **`61 wrong`** findings (`76` total) from the complete route audit (`README.md`, `blocks.md`, `people_paths.md`, and all 22 section files). Ordered with **NOW `#660` and `#708` rows first**, then the README's **Top 10** order, followed by the **14-Check Specification Catalog** (implemented in `staging/gemini/checks/check_*.py`) and the **Complete 76-Finding Ledger** (zero omissions).
- **Live check runs on `a40619f61`:** `tools/check_ramps.py` now **58 of 60 fail** (East End pair `east_west_to_col_6_2_1` & `col_6_2_to_east_west_1` now **PASS** T1/T2/T3 after `#660`!). All **14 new runnable Python checks** in `staging/gemini/checks/` ran live + `--selftest` (`14/14 PASS`) + all `--break=` faults (`FAIL`), with recorded output appended to each `.py` file. Headless Godot checks quote [`existing_checks.md`](existing_checks.md), `NOW.md` (`707`, `708`, `733`), and `DEVLOG.md` Windows 596 (`EASTEND: PASS` E0 grades `+4.56%`/`-4.51%`) & Iter 742/752 because external sweep Godots are active on Sherry (`pgrep -lf godot`).
- **Baseline deltas since `f1a07bd84`:** `check_streets.py` passes; `check_homes.py` passes (item 691); `tools/check_ramps.py` landed and `#660` (Windows 596 `a71a1577b`) brought East End's 2 ramps to **PASS** (`58/60` still fail) + pulled East End roundabouts to `130.0 m` on graded shelves (`EASTEND: PASS`); `tools/ramp_join.gd` gained ambient-traffic checks in Iter 742 (`713`) & Iter 752 (`730`); `#733` queued for parallel-lane dotted paint, drawn taper, gore chevrons & ring-landing edge-line jog; `tighten` J5 (60 motorway/ramp mouth lines) queued as `708`.
- **Write scope:** Specification only (`audit_routes/checks.md`). A Claude builder implements and lands the new checks.

---

## 0. Priority `#660` and `#708` Findings First (12 Findings)

Per `PACK.md` (agreed order, `d9e87e99c`), every finding belonging to **NOW `#660`** (interchange ramps rebuilt to Indiana lengths & outer-lane terminals) and **NOW `#708`** (`tighten` J5 motorway lines running past ramp mouths) is pulled to the top here before the README Top-10 sections:

| Finding ID | Severity | NOW Items | Existing Check Today (Live / Quoted) | Smallest New Check Needed / Look Note |
|---|---|---|---|---|
| `east_west-02` | `blocks` | **`660`**, **`708`**, `707`, `659` | `check_ramps.py`: **FAIL** (`18/18` fail T1/T2/T3: `col_-3_1_to_east_west_1`: `0.0 m`, `12.7 deg`, `66 m`); `tighten`: **FAIL J5** (`TIGHTEN: FAIL (60) pavement 60`) | **C1** (`check_ramp_geometry.py`: lane `≥ 4.88 m`, shoulders `2.44/1.22 m`, termini `≤ 305 m`, grade `≤ 5.0%`, gore chevrons) |
| `north_south-02` | `blocks` | **`660`**, **`708`**, `707`, `659` | `check_ramps.py`: **FAIL** (`25/25` fail T1/T2/T3: `north_south_to_east_west_1`: `0.0 m`, `17.0 deg`, `0 m`); `tighten`: **FAIL J5** | **C1** (`check_ramp_geometry.py`) |
| `ring-02` | `blocks` | **`660`**, **`708`**, `707`, `659` | `check_ramps.py`: **FAIL** (`17/17` fail T1/T2/T3: `ring_to_east_west_1`: `0.0 m`, `22.2 deg`, `0 m`); `tighten`: **FAIL J5** | **C1** (`check_ramp_geometry.py`) |
| `east_west-03` | `blocks` | **`660`**, `638`, `707` | `rampends`: **FAIL** (`20` gaps across 10 `east_west` ramps, `18.0–26.4 m` dark runs) | None needed — `tools/ramp_ends.tscn` already catches all 20 gaps |
| `north_south-03` | `blocks` | **`660`**, `638`, `707` | `rampends`: **FAIL** (`38` gaps across 20 `north_south` ramps incl. 4 bare runs) | None needed — `tools/ramp_ends.tscn` already catches all 38 gaps |
| `east_west-04` | `blocks` | **`660`**, `647`, `659` | `check_ramps.py`: **FAIL** (`col_6_2_to_east_west_1`: `29.5 deg`, `0 m`); `eastend`: **PASS** | **C1** (`check_ramp_geometry.py`) + **C2** (`check_roundabouts.py`); Piece 2 closure visuals are **look-only** |
| `country_north_east-01` | `blocks` | **`660`**, `659`, `647` | `check_ways_look.py`: **FAIL** (`FAULT roundabout: corner_radius 6.0, J7 allows 0 or 4.5`); `eastend`: **PASS** | **C2** (`check_roundabouts.py`: ICD `32–45.7 m`, circ. width `4.9–6.1 m`, `≥ 2.4 m` apron, `≥ 24` chords, `≤ 200 m` dogbone) |
| `east_west-01` | `wrong` | **`660`**, `601` | `check_ways.py`: **PASS**; `check_ways_look.py`: misses white left edge & `3.50 m` lane | **C9** (`check_ways_mutcd.py`: yellow left edge MUTCD §3B.09, `≥ 3.66 m` lane IDM Table 53-2); guide signs **look-only** |
| `north_south-01` | `wrong` | **`660`**, `601` | `check_ways.py`: **PASS**; `check_ways_look.py`: misses white left edge & `3.50 m` lane | **C9** (`check_ways_mutcd.py`); guide signs **look-only** |
| `ring-01` | `wrong` | **`660`**, `601` | `check_ways.py`: **PASS**; `check_ways_look.py`: misses white left edge & `3.50 m` lane | **C9** (`check_ways_mutcd.py`); guide signs **look-only** |
| `ring-03` | `wrong` | **`660`**, `659` | `check_ramps.py`: **FAIL** on terminals (misses partial 2-of-4 ICs, `5.55%` grade & `700 m` termini spacing) | **C1** (`check_ramp_geometry.py`: full 4-movement continuity, `≤ 5.0%` grade, `≤ 305 m` termini spacing) |
| `country_north_east-04` | `wrong` | **`660`**, `659` | `jshape`: **FAIL** (`2` JSHAPE R2 acute/multi-arm faults in section) | None needed — already caught by `tools/junction_shape.gd` |

---

## 1. Top 10 Findings (README Ranked Order)

### Rank 1 — Interchange Ramp Terminals & Geometry (`east_west-02`, `north_south-02`, `ring-02`) — `blocks`
- **NOW items:** `660` (ramps rebuilt to Indiana lengths & outer-lane terminals), `707` (named outer-lane join — landed `eb32a05f9`), `708` (`tighten` J5 motorway lines running through ramp mouths), `659` (roundabouts at ramp tops).
- **Existing checks run on `2f2034894`:**
  - `python3 tools/check_ramps.py` — **YES, CATCHES T1/T2/T3 TODAY (FAIL, exit 1):**
    > `FAIL col_-3_1_to_east_west_1 on east_west: an entrance; from the middle line 0.0 m (the outer edge is 12.5) [T1 FAIL]; angle 12.7 deg (2.5 at most) [T2 FAIL]; beside the motorway 66 m (183 at least) [T3 FAIL]`
    > `FAIL col_6_2_to_east_west_1 on east_west: an entrance; from the middle line 0.0 m (the outer edge is 12.5) [T1 FAIL]; angle 29.5 deg (2.5 at most) [T2 FAIL]; beside the motorway 0 m (183 at least) [T3 FAIL]`
    > `60 ramps judged, 60 fail (docs/ramps.md: Indiana Design Manual, Chapter 48)`
    > `RAMPS: FAIL`
  - `python3 tools/check_ways.py` — **NO (PASS, exit 0):** `WAYS: PASS` (does not test terminal angle, accel/decel length, ramp lane width, or termini spacing).
  - `tighten` (Godot, `NOW.md:211`, item `708`) — **YES, CATCHES MOUTH LINE OVERRUN TODAY (FAIL):** `TIGHTEN: FAIL (60) pavement 60` (`pavement/line`, "a lane or centre line runs on past its arm's mouth, J5").
- **What existing checks still miss → Smallest new check:** **`check_ramp_geometry.py`** (or extend `tools/check_ramps.py` with T4–T7) — measures ramp lane width (`≥ 4.88 m` / 16 ft, IDM Ch. 48 Fig. 48-4 / Table 48-4A), right/left shoulder width (`≥ 2.44 m` / 8 ft right, `≥ 1.22 m` / 4 ft left), diamond termini spacing along crossroad (`≤ 305 m` / 1,000 ft target `244 m` / 800 ft, MoDOT EPG §234.2), max ramp grade (`≤ 5.0%`, IDM §48-5.04(01)), and gore chevron presence (`MUTCD 11th Ed. §3B.05`). **Command:** `python3 tools/check_ramp_geometry.py`. **Made fault:** `--break=width` (shrinks one ramp to `3.5 m`) and `--break=grade` (sets one ramp to `6.0%`) must both exit `1` (`RAMP_GEOM: FAIL`).
- **Look-only aspects:** Visual legibility of gore taper striping and overhead guide-sign placement from driver height (check in Godot shots).

### Rank 2 — Ramp Mouth Pavement Gaps & Dark/Bare Runs (`north_south-03`, `east_west-03`) — `blocks`
- **NOW items:** `638` (ramps that end in grass / dark wedges), `660`, `707`.
- **Existing check:** `godot --headless --path . tools/ramp_ends.tscn -- --solo --map=base:region` (`rampends`, quoted from `existing_checks.md:54, 160-250`) — **YES, CATCHES ALL 58 GAPS TODAY (FAIL, exit 2):**
  > `RAMPENDS gap col_-3_1_to_east_west_1 from (-4847.4, 639.3) to (-4841.7, 622.3), 18.0 m: dark right edge, dark middle, dark left edge`
  > `60 ramps walked, 60 judged; 58 gaps on the map; 4 runs bare, 0 runs buried, 58 runs dark; 30 judged ramps with a gap`
- **Smallest new check:** None needed — `tools/ramp_ends.tscn` already catches all 58 gaps across 30 ramps (and `tools/ramp_join.gd` landed in `eb32a05f9` for named joins). Keep `rampends` in the core/map sweep with its existing `--rampends-break` fault.

### Rank 3 — East End Cut-Down Interchange & Roundabouts (`country_north_east-01`, `east_west-04`) — `blocks`
- **NOW items:** `660` (East End rebuilt first), `647` (East End closure Piece 2 — barricades, Jersey barriers, cut road edge), `659` (roundabouts at every ramp top).
- **Existing checks run on `2f2034894`:**
  - `python3 tools/check_ramps.py` — **YES, CATCHES EAST END RAMPS TODAY (FAIL, exit 1):**
    > `FAIL col_6_2_to_east_west_1 on east_west: an entrance; from the middle line 0.0 m (the outer edge is 12.5) [T1 FAIL]; angle 29.5 deg (2.5 at most) [T2 FAIL]; beside the motorway 0 m (183 at least) [T3 FAIL]`
    > `FAIL east_west_to_col_6_2_1 on east_west: an exit; from the middle line 0.0 m (the outer edge is 12.5) [T1 FAIL]; angle 29.9 deg (2.5 at most) [T2 FAIL]; beside the motorway 0 m (335 at least) [T3 FAIL]`
  - `python3 tools/check_ways_look.py` — **YES, CATCHES ROUNDABOUT LOOK TODAY (FAIL, exit 1):**
    > `FAULT roundabout: corner_radius 6.0, J7 allows 0 or 4.5 (CR2: by the age of the districts that wear it)`
    > `WAYS_LOOK: FAIL (29 kinds, 1 faults)`
  - `python3 tools/plan_east_end.py` — **NO (PASS, exit 0):** `PLAN_EAST_END: PASS` (checks only the standalone SVG drawing constants, not `region.json`).
  - `eastend` (`tools/east_end.tscn`, `existing_checks.md:60`) — **NO (PASS, exit 0):** `EASTEND: PASS` (verifies self-drive traversal only, not NCHRP 1043 roundabout geometry or Piece 2 closure).
- **Smallest new check:** **`check_roundabouts.py`** — measures every `closed: true` / `look: roundabout` way in `region.json`: (1) inscribed circle diameter `32.0–45.7 m` (105–150 ft single-lane, NCHRP Research Report 1043 / Report 672 Exhibit 6-9), (2) circulatory roadway width `4.9–6.1 m` (16–20 ft, NCHRP 1043 §6.5.2), (3) raised mountable truck apron present (`≥ 2.4 m` / 8 ft radial width), (4) vertex chord count (`≥ 24` segments or true arc, preventing `BEND_SHORT = 40 m` junction skipping in `core/ways.gd`), (5) dogbone circle center spacing (`≤ 200 m` for compact diamond vs today's `480 m`), and (6) splitter island + shark's-tooth yield line (`MUTCD 11th Ed. §3D.02`). **Command:** `python3 tools/check_roundabouts.py`. **Made fault:** `--break=width` (drops circulatory width to `4.1 m`) and `--break=apron` (removes truck apron) must exit `1` (`ROUNDABOUTS: FAIL`).

### Rank 4 — Fractured Walking Network (`people_paths-01`, plus companion `blocks-12`) — `blocks` / `wrong`
- **NOW items:** `542` (Damhead walking connection), `602` (The Branches walks), `636` (Walaby's Road Stop walk).
- **Existing check:** `godot --headless --path . -- --host --walknet --map=base:region` (`walknet_region`, quoted from `existing_checks.md:56`) — **YES, CATCHES FRACTURED ISLANDS TODAY (FAIL):**
  > `1403 loops, 33214 points, 5277 crossings, 8 groups; biggest group 321 blocks; 1 small groups` *(Damhead 2 blocks isolated 6,549.3 m)*
- **What existing check misses → Smallest new check:** **`check_walknet_blocks.py`** — static Python check over `mods/base/maps/region.json` + `mods/base/blocks/*.tscn|*.json`: flags every placed commercial, civic, transit, or town block that sets `pavement_ring: false` without declaring non-empty `paths.pavement` loops (`US Access Board PROWAG 36 CFR §R302.1`, continuous pedestrian access route). **Command:** `python3 tools/check_walknet_blocks.py`. **Made fault:** `--break=strip` (drops `paths.pavement` from one placed commercial block with `pavement_ring: false`) must exit `1` (`WALKNET_BLOCKS: FAIL`).

### Rank 5 — Zero Curb Ramps & Detectable Warning Surfaces (`people_paths-02`, `plat-01`, `oxgate-01`) — `blocks` / `wrong`
- **NOW items:** None queued yet (map-wide street/way mesh & `ways_look.json` pass).
- **Existing checks:**
  - `kerbs` (`existing_checks.md:57`) — **NO (PASS):** checks only that kerb colliders do not block road mouths (`0 kerb shapes across mouth`), not curb ramps or DWS.
  - `kerbwalk` (`existing_checks.md:63`) — **NO (PASS):** explicitly confirms vertical `0.22 m` (Oxgate), `0.15 m` (city), and `0.07 m` (Stanehollow) step walls with zero curb ramps.
- **Smallest new check:** **`check_curb_ramps.py`** — parses `mods/base/ways/ways_look.json` and `core/ways.gd` (or a headless probe at sampled crosswalk mouths): verifies (1) curb height `≤ 0.18 m` (7 in, INDOT standard 6 in / `0.15 m`, flagging Oxgate's `0.22 m` / 8.7 in), (2) depressed curb ramp specification present at every marked crosswalk mouth (running slope `≤ 8.33%` / 1:12, `PROWAG 36 CFR §R304.2.2`), and (3) `0.61 m` (24 in) contrasting Detectable Warning Surface (DWS) strip defined at every ramp throat (`PROWAG §R305.1.4`). **Command:** `python3 tools/check_curb_ramps.py`. **Made fault:** `--break=dws` (zeroes DWS width) and `--break=kerb` (sets curb height to `0.22 m`) must exit `1` (`CURB_RAMPS: FAIL`).

### Rank 6 — Damhead Promenade 30% Aprons & `branches_lake_ramp` Earthwork (`blocks-01`, `country_north_east-06`) — `blocks`
- **NOW items:** `685` / `686` (Damhead reservoir & town replacement — old promenade submerged in Windows 576, reusable scene stays in asset library), `602` (Branches lake ramp).
- **Existing checks run on `2f2034894`:**
  - `python3 tools/check_earth.py` — **YES, CATCHES `branches_e1` & `branches_lake_ramp` TODAY (FAIL, exit 1):**
    > `EARTH E2 apart FAIL: branches_e1: the nearest other way branches_lake_ramp 13.3 m off; its own ways (none); branches_lake_ramp is 13.3 m from a line (60 wanted)`
    > `EARTH E3 faces FAIL: branches_lake_ramp: level 0 (set to 17.2) 40 places on open land, its step there at most 5.3 m; level 1 (cut to 16.9) 115 places on open land, its step there at most 0.4 m; level 0 stands 5.3 m off open land over a 4.0 m face`
    > `CHECK_EARTH: FAIL (41 verdicts, 8 earthworks)`
  - Driveway apron slope in `damhead_promenade.tscn` — **NO EXISTING CHECK CATCHES IT.**
- **Smallest new check:** **`check_driveway_aprons.py`** — scans all `mods/base/blocks/*.tscn` apron/ramp `Transform3D` / `rotation` nodes intersecting `paths.pavement`: measures longitudinal apron grade (`tan(tilt) ≤ 8.0%` commercial / `≤ 12.0%` residential, `INDOT Driveway Permit Manual`) and sidewalk cross slope across the driveway (`≤ 2.0%`, `PROWAG §R302.5`). **Command:** `python3 tools/check_driveway_aprons.py`. **Made fault:** `--break=slope` (tilts one apron to `0.291 rad` / `30.0%`, matching today's `damhead_promenade.tscn`) must exit `1` (`DRIVEWAY_APRONS: FAIL`).

### Rank 7 — Zero ADA Parking Stalls & `MAX_PAINT = 40` Truncation (`blocks-02`, `blocks-13`) — `blocks` / `wrong`
- **NOW items:** `575` (Oxgate strip detail), `576` / `636` (Walaby's Road Stop), `551` (Crossroads strip).
- **Existing checks:**
  - `kerbwalk` (`existing_checks.md:63`) — **PARTIAL (WARNING ONLY, DOES NOT FAIL):** logged `WARNING: City: block 'base:mega_mart' has more than 40 paint slabs; the rest are skipped` while still exiting `0` (`PASS`).
  - ADA parking compliance — **NO EXISTING CHECK.**
- **Smallest new checks:**
  1. **`check_paint_cap.py`** — reads `MAX_PAINT` from `core/square.gd` (`40` today) and counts `"paint"` array entries in every `mods/base/blocks/*.tscn|*.json`: fails if any block exceeds `MAX_PAINT` (`MUTCD 11th Ed. Part 3` continuous legible markings; prevents silent 48.7% slab drop on `mega_mart.tscn` & `mall.tscn`). **Command:** `python3 tools/check_paint_cap.py`. **Made fault:** `--break=cap` (appends 45 dummy paint slabs to a fixture block) must exit `1` (`PAINT_CAP: FAIL`).
  2. **`check_parking_ada.py`** — scans all parking-bearing blocks (`mods/base/blocks/` & `tools/make_*.py`): checks (a) at least 1 accessible stall per 25 total stalls (`2010 ADA Standards Table 208.2`, min 1 van-accessible `2.44 m` stall + `2.44 m` striped access aisle, `§502.2–502.3`), (b) two-way 90° drive aisle `≥ 7.32 m` / 24 ft (`ITE Parking Generation`), and (c) stall size `≥ 2.74 × 5.49 m` / 9 × 18 ft. **Command:** `python3 tools/check_parking_ada.py`. **Made fault:** `--break=ada` (removes accessible stalls from one lot) and `--break=aisle` (narrows aisle to `6.5 m`) must exit `1` (`PARKING_ADA: FAIL`).

### Rank 8 — Metro Station Road Overlap (`S1`) & Missing Platform DWS (`plat-03`, `wendwater-02`, `blocks-10`) — `blocks`
- **NOW items:** `352` (station entrances `S2` owed), none queued yet for `plat`/`wendwater` `S1` offset or platform DWS.
- **Existing checks run on `2f2034894`:**
  - `python3 tools/check_section.py plat --quick` — **YES, CATCHES `plat-03` TODAY (FAIL, exit 1):**
    > `FAIL  S1 1 station here`
    > `      ditch_line south_ditch at (-50.0, 30.0): on a street of the squares (the x = -50 line)`
    > `SECTION plat: FAIL (1: S1) (4 owed: K1, S2, D2, A1)`
  - `python3 tools/check_section.py wendwater --quick` — **YES, CATCHES `wendwater-02` TODAY (FAIL, exit 1):**
    > `FAIL  S1 1 station here`
    > `      megacorp_wendwater megacorp_wendwater at (-750.0, -8180.0): on a street of the squares (the x = -750 line)`
    > `SECTION wendwater: FAIL (1: S1) (4 owed: K1, S2, D2, A1)`
  - `python3 tools/check_platform_gap.py` — **NO for DWS (PASS, exit 0):** `PLATFORM_GAP: PASS (6 stations' scenes, 54 ok, 0 wrong)` (verifies platform-to-train gap only, not tactile warning strip).
- **Smallest new check:** **`check_station_dws.py`** — inspects all 6 station scenes/models (`station_open`, `station_under`, `stanehollow_station`, `stanehollow_quarry_station`, `megacorp_tower_station`, `wendwater_station`): verifies a continuous `≥ 0.61 m` (24 in) contrasting yellow tactile edge strip along the full boarding length of every platform (`49 CFR Part 37` / `ADA Transit Platform Guidelines §810.5.2`, `PROWAG §R305`). **Command:** `python3 tools/check_station_dws.py`. **Made fault:** `--break=strip` (drops the tactile strip role/slab from one station) must exit `1` (`STATION_DWS: FAIL`).

### Rank 9 — MUTCD Marking Color, Crosswalk, Stop-Bar & Shoulder Violations (`country_north_east-02`, `country_north_west-01`, `country_south_east-01`, `country_south_west-01`, `stanehollow-01`, plus `east_west-01`, `north_south-01`, `ring-01`, `people_paths-07`) — `wrong`
- **NOW items:** `601` (American Midwest conventions), `660` (motorway markings).
- **Existing checks run on `2f2034894`:**
  - `python3 tools/check_ways_look.py` — **NO (does not check MUTCD colors, crosswalk bar width, stop-bar setback, UK `give_way` lines, or rural shoulders):** fails only on `roundabout: corner_radius 6.0`.
  - `python3 tools/check_ways.py` — **NO (PASS):** `WAYS: PASS`.
- **Smallest new check:** **`check_ways_mutcd.py`** — reads `mods/base/ways/ways_look.json` and `core/ways.gd` constants:
  1. Two-way undivided centerlines (`country`, `street_chips`, `main_street`, `avenue`) must be **yellow** (`H ∈ [38°, 58°]`, never white `#e8e6df`) — `MUTCD 11th Ed. §3B.01`.
  2. Divided-highway left/inner edge lines (`motorway`, `boulevard`) must be **solid yellow** — `MUTCD 11th Ed. §3B.09`.
  3. Crosswalk stripe width must be **`0.30–0.61 m`** (12–24 in; catches today's `0.70 m` / `0.65 m`) — `MUTCD 11th Ed. §3C.03`.
  4. Stop-line setback ahead of crosswalk outer edge must be **`≥ 1.22 m`** (4 ft; catches today's `1.0 m`) — `MUTCD 11th Ed. §3B.19`.
  5. Yield markings must use **US shark's-tooth triangles** (`yield_triangles`), not UK broken double dashed `give_way` lines — `MUTCD 11th Ed. §3B.19 / Fig. 3B-16`.
  6. Rural road paved shoulder `≥ 1.22 m` (4 ft, `INDOT IDM Ch. 53 Table 53-4`) and motorway lane width `≥ 3.66 m` (12 ft, `INDOT IDM Ch. 53 Table 53-2`).
  - **Command:** `python3 tools/check_ways_mutcd.py`. **Made fault:** `--break=centerline` (sets `country` centerline to `#e8e6df`), `--break=crosswalk` (sets bar width to `0.70 m`), and `--break=stopbar` (sets setback to `1.0 m`) must each exit `1` (`WAYS_MUTCD: FAIL`).

### Rank 10 — Locked Square 90° Corners, 30 `JSHAPE R2` Faults & Zero Bikeways (`centre-03`, `plat-01`, all 19 grid-street findings, `people_paths-06`) — `wrong`
- **NOW items:** `384` (corners gate box rollout — currently only 1 of 19 boxes unlocked: `start`), none queued yet for 5-/6-arm conversions or bikeways.
- **Existing checks run on `2f2034894`:**
  - `jshape` (`tools/junction_shape.gd`, `existing_checks.md:55`) — **YES, CATCHES ALL 30 MULTI-ARM/ACUTE FAULTS TODAY (FAIL, exit 1):** `30 JSHAPE R2 faults` (5-arm, 6-arm & acute `< 50°` junctions across `centre` (9), `plat` (6), `inside_ring` (3), `country_north_west` (3), `start` (2), `country_north_east` (2), `country_south_east` (2), `country_south_west` (1), `east` (1), `north_east` (1)).
  - `python3 tools/check_ways_look.py` — **PARTIAL (INFO ONLY):** prints `corners: 19 boxes, on in start; done for item 384: start` without failing on the 18 locked boxes.
  - `python3 tools/check_streets.py` — **NO (PASS on `2f2034894`):** `STREETS: PASS` (checks neighbourhood naming only, not corner radii, curb ramps, or bikeways).
- **Smallest new checks:**
  1. **`check_corners_unlock.py`** — inspects `corners_gate()` in `tools/make_region.py` and `corner_radius` in `mods/base/ways/ways_look.json`: verifies urban/town district boxes have `corner_radius` in **`4.5–9.0 m`** (15–30 ft, `INDOT IDM Ch. 46 §46-2.01`) instead of `0.0 m` square 90° edges. **Command:** `python3 tools/check_corners_unlock.py`. **Made fault:** `--break=lock` (forces `corner_radius = 0.0` on a city look) must exit `1` (`CORNERS_UNLOCK: FAIL`).
  2. **`check_bike_network.py`** — inspects `mods/base/maps/region.json` ways/looks for bike lanes (`≥ 1.52 m` / 5 ft, `FHWA Bikeway Selection Guide`, `MUTCD 11th Ed. Part 9 §9E.02`) and two-way shared-use paths (`≥ 3.05 m` / 10 ft): fails when total bikeway length is `0.0 km` or any designated shared-use path is `< 3.05 m` wide (also catches `people_paths-04` North Arrivals `2.0 m` path). **Command:** `python3 tools/check_bike_network.py`. **Made fault:** `--break=empty` (drops all bikeway ways) must exit `1` (`BIKE_NETWORK: FAIL`).

---

## 2. Compact Catalog of New Checks (14 Checks Total)

Every finding not already caught by an existing check maps to one of these 14 small, deterministic checks (12 pure Python, 2 Godot/hybrid):

| # | Check Name | Measures | Threshold & Standard Citation | Command | Made Fault (must FAIL) |
|---:|---|---|---|---|---|
| C1 | `tools/check_ramp_geometry.py` *(or `check_ramps.py` T4–T7)* | Ramp lane width, right/left shoulders, diamond termini spacing, max grade, gore chevrons, partial-IC missing movements | Lane `≥ 4.88 m` (IDM Table 48-4A); shoulders `2.44/1.22 m`; termini `≤ 305 m` / 800 ft target (MoDOT EPG §234.2); grade `≤ 5.0%` (IDM §48-5.04(01)); gore chevrons (MUTCD §3B.05); full 4-movement IC continuity (IDM Ch. 48) | `python3 tools/check_ramp_geometry.py` | `--break=width` (`3.5 m`), `--break=grade` (`6.0%`), `--break=partial` (drop 2 ramps) |
| C2 | `tools/check_roundabouts.py` | ICD, circulatory width, mountable truck apron, polygon chord count vs `BEND_SHORT`, dogbone spacing, splitter islands & yield lines | Single-lane ICD `32.0–45.7 m` (105–150 ft), circulatory width `4.9–6.1 m`, truck apron `≥ 2.4 m` (NCHRP Report 1043 §6.5 / Report 672 Ex. 6-9); `≥ 24` chords; dogbone spacing `≤ 200 m`; splitter/yield (MUTCD §3D.02) | `python3 tools/check_roundabouts.py` | `--break=width` (`4.1 m`), `--break=apron` (`0 m`), `--break=chords` (`16` sides) |
| C3 | `tools/check_walknet_blocks.py` | Placed commercial/civic/town `.tscn`/`.json` blocks with `pavement_ring: false` lacking `paths.pavement` loops | `0` placed public-destination blocks isolated from `walk_net` (`PROWAG 36 CFR §R302.1`) | `python3 tools/check_walknet_blocks.py` | `--break=strip` (clear `paths.pavement` on a placed commercial block) |
| C4 | `tools/check_curb_ramps.py` | Curb height, crosswalk-mouth curb ramp slope, and tactile DWS width in `ways_look.json` / `core/ways.gd` | Curb `≤ 0.18 m` (7 in, INDOT 6 in std); ramp slope `≤ 8.33%` (PROWAG §R304.2.2); DWS `≥ 0.61 m` (PROWAG §R305.1.4) | `python3 tools/check_curb_ramps.py` | `--break=dws` (`0 m`), `--break=kerb` (`0.22 m`) |
| C5 | `tools/check_driveway_aprons.py` | Block-scene driveway apron tilt (`Transform3D` / `rotation`) and sidewalk cross slope across apron | Commercial apron `≤ 8.0%`, residential `≤ 12.0%` (INDOT Driveway Permit Manual); walk cross slope `≤ 2.0%` (PROWAG §R302.5) | `python3 tools/check_driveway_aprons.py` | `--break=slope` (`0.291 rad` / `30.0%`) |
| C6 | `tools/check_parking_ada.py` | Accessible stall count, stall & access-aisle widths, R7-8 sign, 90° two-way aisle width, stall dimensions, crosswalk from sidewalk/outparcel to door | `≥ 1` ADA stall per 25 spaces, van stall `2.44 m` + aisle `2.44 m` (2010 ADA §§208.2, 502.2–502.3; MUTCD §2B.54); 90° 2-way aisle `≥ 7.32 m` / 24 ft & stall `≥ 2.74 × 5.49 m` (ITE Parking Generation); marked door crosswalk (PROWAG §R302) | `python3 tools/check_parking_ada.py` | `--break=ada` (0 ADA stalls), `--break=aisle` (`6.5 m`) |
| C7 | `tools/check_paint_cap.py` | Paint slab count per block vs `MAX_PAINT` in `core/square.gd:49` | `len(paint) <= MAX_PAINT` for every block (`0` truncated markings, MUTCD Part 3) | `python3 tools/check_paint_cap.py` | `--break=cap` (`MAX_PAINT + 5` slabs on a test block) |
| C8 | `tools/check_station_dws.py` | Platform-edge tactile yellow warning strip on all 6 rail/metro station scenes/models | Continuous `≥ 0.61 m` (24 in) contrasting warning strip along every platform edge (`49 CFR §37`, ADA Transit §810.5.2, PROWAG §R305) | `python3 tools/check_station_dws.py` | `--break=strip` (remove DWS strip from one station) |
| C9 | `tools/check_ways_mutcd.py` | Centerline & divided left-edge paint colors, crosswalk bar width, stop-bar setback, US shark's-tooth yield triangles, rural shoulder width, motorway lane width | Two-way centerline yellow (MUTCD §3B.01); divided left edge yellow (§3B.09); crosswalk bars `0.30–0.61 m` (§3C.03); stop-bar setback `≥ 1.22 m` (§3B.19); yield triangles (§3B.19 Fig. 3B-16); rural shoulder `≥ 1.22 m` & motorway lane `≥ 3.66 m` (IDM Ch. 53) | `python3 tools/check_ways_mutcd.py` | `--break=centerline`, `--break=crosswalk`, `--break=stopbar`, `--break=yield` |
| C10 | `tools/check_corners_unlock.py` | `corners_gate()` locked boxes & street looks with `corner_radius == 0` | Urban/town corners `4.5–9.0 m` (15–30 ft, INDOT IDM §46-2.01), `0` urban district boxes locked at `0.0 m` | `python3 tools/check_corners_unlock.py` | `--break=lock` (set one city look `corner_radius = 0.0`) |
| C11 | `tools/check_stair_ada.py` | Exterior public stair riser height & accessible companion ramp/lift (`bank.tscn`, `motel.tscn`, etc.) | Riser `0.102–0.178 m` (4–7 in, 2010 ADA §504.2, IBC §1011.5); every public building entrance with stairs has a companion ramp (`≤ 8.33%`, §405) or lift (§206.4) | `python3 tools/check_stair_ada.py` | `--break=riser` (`0.20 m`), `--break=no_ramp` (remove accessible route) |
| C12 | `tools/check_ped_ramps.py` | Pedestrian ramp rise per continuous run, intermediate level rest landings, and bilateral handrails (`damhead_rowing_bank`, etc.) | Max `0.76 m` (30 in) rise per run between `≥ 1.52 m` level rest landings (PROWAG §§R407.6, R407.7); handrails both sides (`§R409`) | `python3 tools/check_ped_ramps.py` | `--break=rise` (`1.5 m` rise without landing) |
| C13 | `tools/check_haul_berms.py` | Quarry/mine elevated haul-ramp outer safety berm height & grade (`stanehollow_quarry`) | Outer berm/guardrail `≥ 0.90 m` (mid-axle height) wherever drop-off `> 1.5 m` (`MSHA 30 CFR §56.9300`), grade `≤ 10.0%` | `python3 tools/check_haul_berms.py` | `--break=berm` (remove outer berm on ramp 2) |
| C14 | `tools/check_bike_network.py` | Bike lane width, two-way shared-use path width, off-street connector lighting (`> 100 m`), and non-zero map-wide bikeway length | Bike lane `≥ 1.52 m` (5 ft, MUTCD §9E.02); shared-use path `≥ 3.05 m` (10 ft, FHWA Bikeway Selection Guide); total length `> 0 km`; lighting poles spaced `≤ 40 m` on >100 m paved connectors | `python3 tools/check_bike_network.py` | `--break=empty` (`0 km`), `--break=narrow` (`2.0 m` shared path) |

---

## 3. Complete 76-Finding Coverage Ledger (`15 blocks` + `61 wrong`)

Every single `blocks` (15) and `wrong` (61) finding across all 24 audit files is mapped below. (`Minor` findings — 13 total — are excluded per `PACK.md`.)

### A. All 15 `blocks` Findings

| Finding ID | NOW Item | Existing Check & Status on `2f2034894` (Quoted Line) | New Check / Action |
|---|---|---|---|
| `blocks-01` | `685`/`686` *(old promenade submerged; asset kept)* | None (`check_section country_north_east`: `PASS`) | **C5** (`check_driveway_aprons.py`) — catches `30.0%` (`0.291 rad`) aprons |
| `blocks-02` | `551`, `575`, `576`, `636` | None | **C6** (`check_parking_ada.py`) — catches `0` ADA stalls across all 105 parking blocks |
| `blocks-10` | `352` (`S2` owed) | `check_section.py plat` & `wendwater`: **FAIL `S1`** (`ditch_line south_ditch at (-50.0, 30.0): on a street...`); `check_platform_gap.py`: **PASS** (misses DWS) | **C8** (`check_station_dws.py`) — catches missing `0.61 m` tactile platform edge strips |
| `country_north_east-01` | `660`, `659`, `647` | `check_ways_look.py`: **FAIL** (`FAULT roundabout: corner_radius 6.0, J7 allows 0 or 4.5`); `eastend`: **PASS** (misses NCHRP 1043) | **C2** (`check_roundabouts.py`) — catches `4.1 m` width, `0 m` apron, 16-sided chords, `480 m` spacing |
| `country_north_east-06` | `602`, `685`/`686` | `check_earth.py`: **FAIL** (`EARTH E2 apart FAIL: branches_e1... 13.3 m`; `EARTH E3 faces FAIL: branches_lake_ramp... 5.3 m`) | Keep `check_earth.py` + **C5** (aprons) + **C12** (`check_ped_ramps.py` for switchback) |
| `east_west-02` | `660`, `707`, `708` | `check_ramps.py`: **FAIL** (18/18 `east_west` ramps fail T1/T2/T3: `angle 12.7 deg`, `0.0 m` from middle line); `tighten`: **FAIL J5** | **C1** (`check_ramp_geometry.py`) for lane width, shoulders, spacing, gore chevrons |
| `east_west-03` | `638`, `660`, `707` | `rampends`: **FAIL** (`20` gaps across 10 `east_west` ramps, `18.0–26.4 m` dark runs) | Already caught by `tools/ramp_ends.tscn` |
| `east_west-04` | `660`, `647`, `659` | `check_ramps.py`: **FAIL** (`col_6_2_to_east_west_1`: `angle 29.5 deg`, `beside 0 m`); `eastend`: **PASS** | **C2** (`check_roundabouts.py`) + **C1** (`check_ramp_geometry.py`); Piece 2 closure visuals checked via `east_end` shots |
| `north_south-02` | `660`, `707`, `708` | `check_ramps.py`: **FAIL** (25/25 `north_south` ramps fail T1/T2/T3: `north_south_to_east_west_1`: `angle 17.0 deg`, `beside 0 m`); `tighten`: **FAIL J5** | **C1** (`check_ramp_geometry.py`) |
| `north_south-03` | `638`, `660`, `707` | `rampends`: **FAIL** (`38` gaps across 20 `north_south` ramps incl. 4 bare runs) | Already caught by `tools/ramp_ends.tscn` |
| `people_paths-01` | `542`, `602`, `636` | `walknet_region`: **FAIL** (`8 groups; biggest group 321 blocks; 1 small groups`, Damhead isolated `6,549.3 m`) | Keep `walknet_region` + **C3** (`check_walknet_blocks.py`) |
| `people_paths-02` | None yet | `kerbs`: **PASS**; `kerbwalk`: **PASS** (measures `0.22 m` vertical step without failing) | **C4** (`check_curb_ramps.py`) — catches `0` curb ramps, `0` DWS, and `0.22 m` curb wall |
| `plat-03` | `352` | `check_section.py plat --quick`: **FAIL** (`FAIL S1 1 station here / ditch_line south_ditch at (-50.0, 30.0): on a street...`) | Already caught by `check_section.py plat` (`S1`) + **C8** (`check_station_dws.py`) |
| `ring-02` | `660`, `707`, `708` | `check_ramps.py`: **FAIL** (17/17 `ring` ramps fail T1/T2/T3: `ring_to_east_west_1`: `angle 22.2 deg`, `beside 0 m`); `tighten`: **FAIL J5** | **C1** (`check_ramp_geometry.py`) |
| `wendwater-02` | `352` | `check_section.py wendwater --quick`: **FAIL** (`FAIL S1 1 station here / megacorp_wendwater at (-750.0, -8180.0): on a street...`) | Already caught by `check_section.py wendwater` (`S1`) + **C8** (`check_station_dws.py`) |

### B. All 61 `wrong` Findings

#### B1. Block & Parking Findings (9 `wrong` findings)
| Finding ID | NOW Item | Existing Check & Status on `2f2034894` | New Check / Look Note |
|---|---|---|---|
| `blocks-03` | `575`, `551` | `check_town.py`: **PASS** (misses `6.5 m` aisle & missing strip crosswalks) | **C6** (`check_parking_ada.py`) — catches `AISLE_C = 6.5 m < 7.32 m` & missing door crosswalks; drive-thru sign legibility is **look-only** |
| `blocks-04` | `636`, `576` | None (`check_section country_south_east`: **PASS**) | **C6** (`check_parking_ada.py`) + **C9** (`check_ways_mutcd.py` `0.65 m > 0.61 m` crosswalk bars) + **C3** (`pavement_ring: false`) |
| `blocks-05` | `602`, `542` | `check_earth.py`: **FAIL** (`branches_e1` E2 `13.3 m`, `branches_lake_ramp` E3 `5.3 m`) | Keep `check_earth.py` + **C3** (`check_walknet_blocks.py`) + **C4** (`check_curb_ramps.py`) |
| `blocks-06` | None yet | None | **C6** (`check_parking_ada.py`, 0 ADA visitor stalls) + **C5** (`check_driveway_aprons.py`, missing `YardGate` curb cut) |
| `blocks-07` | None yet | None | **C6** (`check_parking_ada.py`, 0 pump-to-door crosswalk & 0 ADA bay) + **C3** (`pavement_ring: false`) |
| `blocks-08` | None yet | None | **C6** (`check_parking_ada.py`, ADA/walkways) + **C11** (`check_stair_ada.py` for `motel.tscn` upper-walkway stairs) |
| `blocks-12` | `542`, `636` | `walknet_region`: **FAIL** (groups) — does not report missing placed squares by block | **C3** (`check_walknet_blocks.py`) — catches all 204 isolated placed squares |
| `blocks-13` | None yet | `kerbwalk`: **PASS** (prints `WARNING: ... has more than 40 paint slabs` without failing) | **C7** (`check_paint_cap.py`) — catches `78 > 40` paint slabs on `mega_mart.tscn` & `mall.tscn` |
| `blocks-14` | None yet | `bankwalk`: **PASS** (measures `0.20 m` step risers cleanly for capsules without failing ADA) | **C11** (`check_stair_ada.py`) — catches `0.20 m > 0.178 m` risers & missing ramp/lift |

#### B2. Motorways, Interchanges, Circle & Country Roads (13 `wrong` findings)
| Finding ID | NOW Item | Existing Check & Status on `2f2034894` | New Check / Look Note |
|---|---|---|---|
| `east_west-01` | `660`, `601` | `check_ways.py`: **PASS**; `check_ways_look.py`: misses white left edge & `3.50 m` lane | **C9** (`check_ways_mutcd.py`: yellow left edge §3B.09, `3.66 m` lane IDM Ch. 53); overhead guide-sign readability is **look-only** |
| `north_south-01` | `660`, `601` | `check_ways.py`: **PASS**; `check_ways_look.py`: misses white left edge & `3.50 m` lane | **C9** (`check_ways_mutcd.py`); overhead guide-sign placement is **look-only** |
| `ring-01` | `660`, `601` | `check_ways.py`: **PASS**; `check_ways_look.py`: misses white left edge & `3.50 m` lane | **C9** (`check_ways_mutcd.py`); overhead guide-sign placement is **look-only** |
| `ring-03` | `660`, `659` | `check_ramps.py`: **FAIL** on terminals (misses partial 2-of-4 ICs, `5.55%` grade & `700 m` spacing) | **C1** (`check_ramp_geometry.py`: partial IC continuity, `≤ 5.0%` grade, `≤ 305 m` termini spacing) |
| `centre-01` | `659` | `check_circle.py`: **PASS** (`CIRCLE: PASS`, misses 19-sided `BEND_SHORT` chords & roundabout markings) | **C2** (`check_roundabouts.py`, chord count & yield lines) + **C4** (`check_curb_ramps.py`) |
| `country_north_east-02` | `601` | `check_ways_look.py`: misses white centerline & `0.30 m` shoulder on 21 country roads | **C9** (`check_ways_mutcd.py`: yellow centerline §3B.01, `≥ 1.22 m` shoulder, shark's-tooth yield lines) |
| `country_north_east-03` | `573` | `check_earth.py`: **FAIL** (`EARTH E2 apart FAIL: north_arrivals: ... 0.0 m off`); `check_ways.py`: **PASS** | Keep `check_earth.py` + **C9** (`check_ways_mutcd.py`, white centerline/shoulder) |
| `country_north_east-07` | `573` | `check_north_arrivals.py`: **PASS** (`NORTH ARRIVALS: PASS`, misses ADA stall & unlit 420 m path) | **C6** (`check_parking_ada.py`, 18-bay lot) + **C14** (`check_bike_network.py`, `2.0 m` unlit path) |
| `country_north_west-01` | `601` | `check_ways_look.py`: misses white centerline & `0.30 m` shoulder on 15 country roads | **C9** (`check_ways_mutcd.py`) |
| `country_south_east-01` | `601` | `check_ways_look.py`: misses white centerline & `0.30 m` shoulder on 15 country roads | **C9** (`check_ways_mutcd.py`) |
| `country_south_west-01` | `601` | `check_ways_look.py`: misses white centerline & `0.30 m` shoulder on 14 country roads | **C9** (`check_ways_mutcd.py`) |
| `inside_ring-01` | `601` | `check_ways_look.py`: misses white centerline & `0.30 m` shoulder on `omni_mart_access` | **C9** (`check_ways_mutcd.py`) |
| `mill-01` | `601` | `check_ways_look.py`: misses white centerline & `0.30 m` shoulder on `mill_town_street_ew/ns` | **C9** (`check_ways_mutcd.py`) |

#### B3. City Avenues, Bridges, Town Main Streets & Quarry Haul Ramps (7 `wrong` findings)
| Finding ID | NOW Item | Existing Check & Status on `2f2034894` | New Check / Look Note |
|---|---|---|---|
| `centre-02` | `601` | `kerbs`: **PASS**; `check_ways_look.py`: misses `0.70 m` crosswalk bars, `1.0 m` stop bar, `give_way` | **C4** (`check_curb_ramps.py`) + **C9** (`check_ways_mutcd.py`) |
| `inside_ring-02` | `601` | `check_ways.py`: **PASS** (`west_bridge`, `north_west_bridge`, `south_bridge`) | **C4** (`check_curb_ramps.py`) + **C9** (`check_ways_mutcd.py`) |
| `north_east-01` | `601` | `check_ways.py`: **PASS** (`crescent`) | **C4** (`check_curb_ramps.py`) + **C9** (`check_ways_mutcd.py`) |
| `oxgate-01` | `601` | `kerbwalk`: **PASS** (measures `0.22 m` kerb without failing) | **C4** (`check_curb_ramps.py`, flags `0.22 m > 0.18 m` kerb & 0 ramps) + **C9** (`check_ways_mutcd.py`) |
| `stanehollow-01` | `601` | `check_ways_look.py`: misses white centerline on `street_chips` & `0.70 m` crosswalks | **C9** (`check_ways_mutcd.py`) + **C4** (`check_curb_ramps.py`) |
| `start-01` | `601` | `check_ways.py`: **PASS** (`east_bridge`) | **C4** (`check_curb_ramps.py`) + **C9** (`check_ways_mutcd.py`) |
| `stanehollow-03` | None yet | `check_earth.py`: **PASS** (`EARTH E4 ramps PASS: stanehollow_quarry: 4 ramps, the steepest 1 in 10.0`; misses outer berms) | **C13** (`check_haul_berms.py`, MSHA `30 CFR §56.9300` outer safety berms) |

#### B4. Pedestrian Paths, Crosswalk Markings & Bikeways (4 `wrong` findings)
| Finding ID | NOW Item | Existing Check & Status on `2f2034894` | New Check / Look Note |
|---|---|---|---|
| `people_paths-03` | `685`/`686` | `check_earth.py`: **PASS** on `damhead_rowing_bank` (checks grade only, misses PROWAG `0.76 m` max rise per run & handrails) | **C12** (`check_ped_ramps.py`, PROWAG §§R407.6, R407.7, R409) |
| `people_paths-04` | `573` | `check_north_arrivals.py`: **PASS** (misses `2.0 m` shared-use width & unlit 420 m path) | **C14** (`check_bike_network.py`, `≥ 3.05 m` shared-use width & lighting) + **C4** (`check_curb_ramps.py`) |
| `people_paths-06` | None yet | None | **C14** (`check_bike_network.py`, fails when map-wide bike/greenway length is `0.0 km`) |
| `people_paths-07` | `601` | `check_ways_look.py`: misses `0.70 m` crosswalk stripes, `1.0 m` stop-bar setback, UK `give_way` lines | **C9** (`check_ways_mutcd.py`, MUTCD §§3C.03, 3B.19) |

#### B5. Multi-Arm & Acute Junctions — All 10 `JSHAPE R2` Section Findings (10 `wrong` findings)
All 10 findings below are **already caught today** by headless Godot **`tools/junction_shape.gd` (`jshape`, exit `1`, `30 JSHAPE R2 faults`, quoted in `existing_checks.md:55`)**. No new check is needed; keep `jshape` active in the map sweep and pair fixes with **C2** (`check_roundabouts.py`) where 5-arm hubs convert to roundabouts:
- `centre-03` (`9` R2 faults, NOW: none yet — overlaps `384`/`659`)
- `plat-01` (`6` R2 faults, NOW: none yet)
- `country_north_west-02` (`3` R2 faults, NOW: none yet)
- `inside_ring-03` (`3` R2 faults, NOW: none yet)
- `country_north_east-04` (`2` R2 faults, NOW: `660`/`659`)
- `country_south_east-02` (`2` R2 faults, NOW: none yet)
- `start-02` (`2` R2 faults, NOW: none yet)
- `country_south_west-02` (`1` R2 fault, NOW: none yet)
- `east-01` (`1` R2 fault, NOW: none yet)
- `north_east-02` (`1` R2 fault, NOW: none yet)

#### B6. Grid Street Curb Ramps, Square 90° Corners & MUTCD Markings — All 18 Section Grid Findings (18 `wrong` findings)
On `2f2034894`, `python3 tools/check_streets.py` now **PASSES** (`STREETS: PASS` — checks neighbourhood naming only), and `python3 tools/check_ways_look.py` reports `corners: 19 boxes, on in start; done for item 384: start` without failing on the 18 locked boxes. Every one of the 18 section grid findings below is caught cleanly by **C4** (`check_curb_ramps.py`, `PROWAG §§R304/R305`), **C9** (`check_ways_mutcd.py`, `MUTCD §§3B.01/3B.19/3C.03`), and **C10** (`check_corners_unlock.py`, `INDOT IDM §46-2.01`, item `384` — except `start-03`, which already has `corners_gate` unlocked and only needs C4 + C9):
- `start-03` (`downtown`, 11 sq / 16 edges — `corners_gate` already ON; needs **C4 + C9**; NOW: `601`)
- `centre-04` (`downtown`, 36 sq / 72 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `plat-02` (`downtown`/`capitol`, 54 sq / 93 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `north-01` (`north_side`, 220 sq / 418 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `north_east-03` (`north_east`, 209 sq / 365 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `east-02` (`east_side`, 72 sq / 127 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `south-01` (`south_side`, 45 sq / 77 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `west-01` (`industry`, 110 sq / 196 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `inside_ring-04` (`(default)`, 5 sq — **C4 + C9 + C10**; NOW: `384`, `601`)
- `stanehollow-02` (`quarry_town`/`(default)`, 23 sq / 30 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `oxgate-02` (`farm_town`, 16 sq / 24 edges, `0.22 m` kerb — **C4 + C9 + C10**; NOW: `384`, `601`)
- `mill-02` (`mill_town`, 1 sq — **C4 + C9 + C10**; NOW: `384`, `601`)
- `mrmc-01` (`(default)`, 38 sq / 62 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `wendwater-01` (`(default)`, 40 sq / 66 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `old_pit-01` (`(default)`, 1 sq — **C4 + C9 + C10**; NOW: `384`, `601`)
- `country_north_east-05` (`(default)`, 44 sq / 60 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `country_south_east-03` (`(default)`, 25 sq / 40 edges — **C4 + C9 + C10**; NOW: `384`, `601`)
- `country_south_west-03` (`oxgate_edge`, 103 sq / 166 edges — **C4 + C9 + C10**; NOW: `384`, `601`)

*(Look-only aspects across grid streets: visual weathering, street-furniture spacing feel, and curb texture transitions cannot be judged by a Python/Godot metric check — verify via `tools/shots.gd` day/rain views.)*
