# Outer Southwest Quadrant (`country_south_west`) — Master Spec

**Status:** APPROVED SPEC — Locked by walaby (2026-12-25). **Go-ahead trigger:** Enter production after Oxgate + `tools/pack.ps1` release export are green on `main` (and sequenced behind or alongside Wend County / NW world placement).  
**Scope:** Outer `country_south_west` (`[-100, 0, 4, 103]`) outside the built Oxgate town districts — covering **Site 1 (Converted Former Prison → Low-Income Housing & Social Services)**, **Site 2 (Abandoned Mid-Construction Theme Park / Physics Sandbox)**, **2 rural commercial outcroppings**, **2 South Wend boat launches**, and wild river-bluff countryside.  
**Purpose:** Conflict-free, verified blueprint grounded directly against live `mods/base/maps/region.json` so builders can split Outer SW into disjoint layers without guessing coordinates, terrain, or canon.

---

## 1. Boundary, Existing Live Content & Hard Canon

### 1.1 Quadrant Extent & Existing Built Zones (`region.json`)
- **Quadrant bounds** (`tools/map_sections.json`): `squares: [[-100, 0, 4, 103]]` (`x: -10050..+450 m`, `z: -50..+10350 m`).
- **Existing built content in SW (do NOT disturb)**:
  - **Oxgate**: `town_extents.oxgate` `[-81, 59, -58, 78]` plus surrounding built Oxgate districts (`oxgate_lumber_yard` `[-6676..-6518, 5476..5568]`, `oxgate_truck_stop` `[-6349..-6251, 5168..5306]`, `oxgate_college` `[-3338..-2722, 7630..7933]`, `oxgate_gorge` `[-8448..-8063, 7452..10245]`, `oxgate_arm_north`, and south fairgrounds/lanes `z = 8950..9900`).
  - **MRMC Robot Works**: `i = -74..-64, j = 0..4` (`@ (-6950, 150)`).
  - **Port Accord / Ring SW arc**: `inside_ring` `[-26, -34, 25, 16]` (`ring` motorway + `east_west` / `north_south` interchanges).
  - **Walaby's Road Stop (SE reference)**: Just across the N–S highway at `(765, 5382)` / `[800, 5464]` — **single Walaby's on the entire map**; never duplicate in SW.

### 1.2 Canon Corrections Locked by Owner (2026-12-25)
1. **Zero active prisons in 2030**: Old Wyrlstone (`i = -82..-76, j = 0..4`) has **0 placed blocks** in `region.json` and stays decommissioned open ground/MRMC buffer. The former prison concept lives at **Site 1** as converted **low-income housing & social services** (no active cells, no inmates, no prison guards; law enforcement is `"the police"`).
2. **Site 2 is an abandoned mid-construction theme park & physics sandbox**: Construction halted mid-build — exposed steel coaster spines, unfinished concrete footers, half-built stunt ramps, gantry cranes, construction trailers, and open terrain built specifically as a **player vehicle & physics sandbox**.
3. **SW Arcology is CUT**: The arcology became **The Branches** and is already built on the NE side of the map (`x ~ +6520..+6750, z ~ -5455..-5328`). The old SW circle (`i = -16..-2, j = 82..95`) stays **wild South Wend river bluffs** (`main` river cuts its west edge at `x = -1605..-1665, z = 8165..8519`, with 10 water cells and 14 bluff cells up to `28.8 m`).
4. **Standard 2030 Guardrails**: Strict American English & units; zero cows / zero dairies; zero real-world brands (Omni Mart for convenience stores); `1-mat` painted-sheet + `_far.glb` gate; Gully's / "No Dead Interiors" benchmark on every enterable building.

---

## 2. Verified Conflict-Free Site Footprints (`region.json` Audited 2026-12-25)

### 2.1 Site 1 — Converted Former Prison (Low-Income Housing & Social Services)
- **Locked Footprint**: `i = -41..-26, j = 6..14` (`16 × 9` squares; `x = -4150..-2550 m`, `z = 550..1450 m`).
- **Live Conflict Audit**:
  - **0 placed cells**, 0 rivers, 0 waters, 0 earthworks, 0 rail.
  - **Terrain**: Dead flat (`8.2 m`–`9.4 m`, `0` water, `0` steep drops).
  - **Ramp Clearance (CRITICAL)**: Row `j = 5` (`z = 450..550`) is **excluded** because the NE corner (`x = -2825..-2550, z = 450..532`) clips the `east_west_to_ring_2` motorway ramp (`z` reaches `532 m`). Starting at `j = 6` (`z >= 550`) clears the ramp cleanly while preserving direct highway/Ring access at the front gate.
- **Planned Layout**:
  - **Old perimeter wall**: Partially demolished / opened with public walking paths and murals (repurposed 1970s masonry, zero razor wire).
  - **West wings**: Converted low-income apartments & family housing (repainted `1-mat` exteriors, added balconies, courtyard entries).
  - **East wings**: Enterable **Social Services & Job Center** + **Community Clinic & Food Pantry** (Gully's interior benchmark).
  - **Central yard**: Former exercise yard converted to a community garden, basketball courts, and playground.
  - **Front gatehouse**: Converted into a Port Accord bus loop shelter & welcome kiosk, with a small corner **Omni Mart** on the east apron.

### 2.2 Site 2 — Abandoned Mid-Construction Theme Park (Physics Sandbox)
- **Locked Footprint**: `i = -64..-33, j = 16..47` (`32 × 32` squares = `3.2 km × 3.2 km`; `x = -6450..-3250 m`, `z = 1550..4750 m`).
- **Dense Core**: `i = -56..-41, j = 24..39` (`16 × 16` squares) for the main unfinished ride structures, coaster spines, and stunt setpieces, surrounded by wooded buffer, dirt staging lots, and drainage berms.
- **Live Conflict Audit**:
  - **0 conflicts**: 0 placed cells, 0 homes, 0 earthworks, 0 waters, 0 rivers, 0 tree stands, 0 rail lines.
  - **Pre-Carved Mile-Road Frame**: `region.json` already stops `col_-3_1` at `z = 1550`, resumes `col_-3_2` at `z = 4750`, and stops `row_2_1` at `x = -6450`. The four perimeter mile roads (`row_1_1` at `z = 1550`, `row_3_1` at `z = 4750`, `col_-4_2` at `x = -6450`, `col_-2_2` at `x = -3250`) frame the exact 2×2 mile-square box with zero interior crossings.
  - **South Edge Trim**: Capped at `j = 47` (`z <= 4750`) to stay cleanly north of `row_3_1`, leaving ~400 m of buffer above `oxgate_truck_stop` (`z = 5168..5306`).
  - **Terrain**: Gently rolling (`8.6 m`–`20.4 m`, `0` water, `0` cliffs `>4 m/cell`) — ideal for natural jump grades, coaster footers, and earthen berms.
- **Physics Sandbox Setpieces (Mid-Construction Theme)**:
  - **Unfinished Steel Coaster & Mega-Ramp**: Half-decked lift hill and broken drop-track usable as a high-speed vehicle launch ramp with clear landing runoff.
  - **Half-Built Ferris Wheel / Tower Crane Yard**: Static steel lattice frames, stacked shipping containers, concrete culverts, and destructible/movable construction props (barrels, cones, jersey barriers, wood pallets).
  - **Dry Lazy-River / Flume Trench**: Concrete banked bowl for drifting, BMX/e-bike tricks, and vehicle stunt runs.
  - **Abandoned Ticket Plaza & Construction Trailers**: Enterable site-office trailers (blueprints on tables, hard hats, lore notes explaining why Megacorp/developer walked away mid-build) + half-paved mega parking lot for open driving tests.

### 2.3 Rural Outcroppings & South Wend Boating Nodes
- **Outcrop A (`[-49..-48, 15..16]`, `row_1_1` × `col_-3_1`)**: Small commercial crossroads at the north entrance to Site 2 — **Omni Mart #3**, regional bus stop, and gravel truck pull-off.
- **Outcrop B (`[-33..-32, 55..56]`, `col_-2_2` south of `row_3_1`)**: Rural grain co-op, autonomous greenhouse cluster, and gas/charging crossroads linking Site 2 to Oxgate College.
- **Boat Launch S1 (`(-1150, 3800)`) & Boat Launch S2 (`(-1520, 7450)`)**: Concrete public ramps along the live `main` (South Wend) river (`<= 1.0 m` swim-out apron height, `<= -4.0 m` channel depth, small gravel parking lot).

---

## 3. Recommended Layer Split (When SW Enters Production)
1. **Layer 1 (`sw-prison-housing`)**: Site 1 (`i = -41..-26, j = 6..14`) + gatehouse bus loop + Omni Mart.
2. **Layer 2 (`sw-theme-park-sandbox`)**: Site 2 (`i = -64..-33, j = 16..47`) core coaster/ramp/flume setpieces, staging lots, enterable site trailers, and physics props.
3. **Layer 3 (`sw-outcroppings-and-river`)**: Outcrops A & B, Boat Launches S1 & S2, and rural SW farmsteads / orchards between MRMC, Site 2, and Oxgate.
