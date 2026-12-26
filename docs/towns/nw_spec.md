# Northwest Quadrant (`country_north_west`) — Master Spec

**Status:** APPROVED SPEC — Locked by walaby (2026-12-25). **Go-ahead trigger:** Start world placement immediately once Oxgate + `tools/pack.ps1` release export are green on `main` (do not wait for Jan 1 if Oxgate finishes early). Pre-baked `1-mat` assets (`agy/*`) run in parallel now.  
**Scope:** `country_north_west` (`[-100, -104, 4, -1]`) including Tolvermill, the Upper & Lower Wend boating corridor, rural homesteads, major-intersection commercial outcroppings, and Wendwater Laboratories tie-ins.  
**Purpose:** Zero-ambiguity blueprint so once NW enters production, builders execute disjoint pieces without stopping to ask design, coordinate, lore, or verification questions.

---

## 1. Boundary, County Identity & Hard Canon

### 1.1 Map Extent & Sub-Sections
- **Quadrant bounds** (`tools/map_sections.json`): `squares: [[-100, -104, 4, -1]]` (`x: -10050..+450 m`, `z: -10450..-50 m`; ~10.5 km × 10.4 km, bounded south by the east–west highway and east by the north–south highway).
- **Existing placed cells in NW (outside the Ring)**:
  - `[-64, -67]` — `base:mill_falls` (Tolvermill grist mill, dam, falls, covered bridge).
  - `[-11..-2, -84..-81]` — `base:wendwater_a1..j4` (40 squares of Wendwater Laboratories + underground `base:wendwater_station` at `(-750, -8180)`).
- **Tolvermill planning extent** (`map_sections.json`, `town_extents.tolvermill`): `[-72, -77, -56, -64]` (17 × 14 squares). The old blue rectangle south of Tolvermill on early terrain sketches is **excluded by owner direction**—Tolvermill stays compact inside its circle/extent.
- **SW Border Canon Correction (`mrmc`, `[-82, -1, -64, 4]`)**:
  - Keep **MRMC** (Megacorp robot works) on the E–W highway border.
  - **Wyrlstone State Prison is NOT an active prison** (hard canon: zero active prisons or cells in 2030). Its site is decommissioned from the NW border and moved to the **SW quadrant black circle** (`x ~ -4100..-2600`, `z ~ +500..+1400`, just south of the E–W highway and west of the Ring) as a **former prison converted into low-income housing and social services** (tracked in the future SW spec, not NW). Any leftover NW-side `j = -1` prison squares become open machine-farm / MRMC buffer ground.

### 1.2 County Identity & Tone
- **County name**: **Wend County** (separate from Oxgate County, Damhead, and Stanehollow).
- **Character**: Mostly rural, quiet, water-oriented county.
  - **Tolvermill** feels like a **quiet near-ghost town** Sunday through Wednesday (a handful of shift commuters, boarded-up Megacorp Properties houses, slow cafe, walking-only mill grounds) that wakes up for the **Thursday–Saturday River & Boat Festival**.
  - **Open country**: Rural housing and riverfront homesteads with private boat docks, creek valleys, woods along the Wend, rolling Michigan-style kettle ponds toward the northeast, and **three small commercial outcroppings** strictly at major intersections.
  - **Rail-free public county**: No public passenger train or metro line in NW (`make_layout.py` rule preserved). The only track in NW is Megacorp's private underground employees-only shuttle (`megacorp_wendwater` ↔ Megacorp Tower).
- **No Bull Mode / Social Credit**:
  - Open low-camera countryside around Tolvermill and the Wend (low ambient surveillance).
  - **Wendwater Laboratories** (`[-12, -85, -1, -80]`) is a high-security corporate enclave with strict gate checks and rapid response on trespass.

### 1.3 Non-Negotiable Canon & Style Guardrails
1. **Strict American English & American units** in all player-facing signs, posters, UI, and dialogue (miles, feet, trucks, highways, parking lots, neighborhood, license—fix any British holdovers from `mods/base/lore/city.md` before text hits signs).
2. **Zero cows / zero active dairies** (2030 canon: grain, orchards, row crops, and autonomous greenhouses only).
3. **Zero active prisons or jail cells**; law enforcement is `"the police"` (no badges/ranks).
4. **Zero real-world brands**; ubiquitous convenience stores are **Omni Mart** (Walaby's Road Stop exists once on the entire map, in SW—never duplicate in NW).
5. **Independent Tolvermill Mill**: The grist mill and **Tolvermill Flour** belong to the miller's family, NOT Megacorp. Wendwater leases river water above the falls from the miller's family and sponsors festival tents.
6. **No Dead Interiors & Gully's Benchmark**: Every named commercial, civic, and featured homestead/wharf building has a real walkable interior, interactive doors/props, and low-poly procedural pixel-art finish matching Gully's.
7. **Privacy**: Never put real user/machine paths in tracked files; `walaby` / `namelesswalaby` only where explicitly authorized.

---

## 2. Macro Infrastructure, Boating Network & Prerequisite Fixes

### 2.1 Existing Road Grid (`mods/base/maps/region.json`)
All coordinates below are verified from `region.json`:
- **Diagonal Spine**: `old_highway` (`(-750, -950)` → `(-9740, -9920)`), 2-lane country highway running up the Wend's east bank past Tolvermill to the NW map corner.
- **East–West Mile Roads (1,600 m grid)**:
  - `row_-6_1`: `z = -9650` (full width)
  - `row_-5_1`: `z = -8050` (`x = -6450` east past Wendwater to N–S highway interchange `row_-5_1_to_north_south_2`)
  - `row_-4_1`: `z = -6450` (`x = -9650..-8050`) and `row_-4_2`: `z = -6450` (`x = -4850..+4750`)
  - `row_-3_1`: `z = -4850` (full width across the Wend & Old Highway to N–S highway interchange `row_-3_1_to_north_south_2`)
  - `row_-2_1`: `z = -3250` (`x = -9650..-3250`)
  - `row_-1_1`: `z = -1650` (`x = -9650..-4850`)
  - `row_0_1`: `z = -50` (`x = -9650..-4850`)
- **North–South Mile Roads (1,600 m grid)**:
  - `col_-6_1`: `x = -9650` (west edge)
  - `col_-5_1`: `x = -8050` (`z = -6450` south)
  - `col_-4_1`: `x = -6450` (`z = -9650..-8050`) and `col_-4_2`: `x = -6450` (`z = -4850` south to Oxgate)
  - `col_-3_1`: `x = -4850` (full NW north–south)
  - `col_-2_1`: `x = -3250` (`z = -9650..-3250`)
  - `col_-1_1`: `x = -1650` (`z = -9650..-4850`)
  - `col_0_1`: `x = -50` (`z = -9650..-4850`)
- **Tolvermill Local Roads**:
  - `mill_town_street_ew`: `(-6350, -6850) -> (-6150, -6850)`
  - `mill_town_street_ns`: `(-6250, -6950) -> (-6250, -6750)`
  - `mill_town_link`: `(-6250, -6950) -> (-6450, -8050)` (connects Tolvermill north to `row_-5_1` → Wendwater works)
  - `mill_town_bridge`: `(-6350, -6850) -> (-8050, -6450)` (crosses the Wend at `[-64, -67]` covered bridge to the west bank)

### 2.2 Prerequisite Technical Debt (Piece 0 — Must Pass Before Blocks Land)
1. **`country_north_west` R2 Junction Fix**: Resolve the 3 road junctions currently failing `python tools/check_section.py country_north_west` on R2 so the baseline section is green before any new squares are added.
2. **`Q10` (`boatdam` D4) Fix**: Fix the `0.08 m` dam crest dry-hull issue at `base:mill_falls` (`[-64, -67]`) so a boat at full throttle cleanly goes over the dam crest and lands afloat 5/5 runs (host + guest).

### 2.3 Wend River Boating & Dock Accessibility Network
The Wend (`"main"`, width `60 m`) runs ~10 km diagonally across NW:
`(-10000, -9200)` → `(-9000, -8547)` → `(-8016, -7870)` → `(-7051, -7166)` → **Tolvermill Dam `[-64, -67]`** → `(-6109, -6433)` → `(-5193, -5666)` → `(-4310, -4862)` → `(-3469, -4014)` → `(-2684, -3115)` → Port Accord Ring (`ferry_coldacre` at `[-22, -26]`).

**Boating Engineering Rules (from `docs/towns/oxgate_traps.md` lessons)**:
- **Bed depth**: Maintain `<= -4.0 m` navigable channel depth along all boatable reaches and around every ramp and dock (never add extra `waters` sheets—rely on the single sea sheet at `y = 0` or the existing mill pond level above the dam).
- **Swim-out height**: Every dock deck, quay, and launch apron sits at `<= 1.0 m` above water surface (max climb-out is `1.1 m`), with water-entry steps or a sloped concrete ramp at every public launch.
- **Bridge clearance**: Every road bridge crossing the Lower Wend (`row_-3_1` near `(-4310, -4862)` and `old_highway` / Ring approaches) must provide `>= 4.5 m` air clearance above water level so the passenger ferry, skiff, and runabout pass underneath unobstructed.
- **3 Public Boat Launches** (gravel/concrete ramp + parking for `<= 6` vehicles + fuel/tie-up cleats + static boat trailer props in at most 2 bays—no towed trailers):
  1. **Upper Wend Public Launch** (`[-79, -78]`, off Old Highway near `(-7950, -7820)`): Access to the mill pond and Upper Wend homesteads above the dam.
  2. **Tolvermill Festival Wharf & Slips** (`[-65, -66]` & `[-64, -66]`, just below/beside the falls & fairground): Covered wooden boat slips, wharf shops, and 3 permanent boat spawn berths (passenger ferry, aluminum skiff, wooden runabout).
  3. **Lower Wend Bridge Launch** (`[-44, -49]`, off `row_-3_1` west bank near `(-4380, -4880)`): Mid-quadrant public boat ramp linking the Lower Wend homestead corridor directly down to Port Accord.

---

## 3. Settlements, Commercial Outcroppings & Rural Zones (Exact Squares)

### 3.1 Tolvermill (`[-72, -77, -56, -64]`) — Quiet Mill Town & Festival Grounds
Outside Thu–Sat festival days, Tolvermill is sparse, quiet, and half-asleep—most doors shut mid-afternoon except the general store, shift cafe, and mill porch.

| Zone | Exact Squares | What Goes Here |
|---|---|---|
| **Mill Grounds (Walking-Only)** | `[-64, -67]` (existing `mill_falls`), `[-65, -67]` | Existing grist mill, dam, falls, covered bridge. Add walking-only bollards at bridge approaches, mill-porch flour shop (Tolvermill Flour), river overlook benches. |
| **Village Green & Ghost-Town Core** | `[-63..-61, -69..-67]` | Central grass green, **Works Bus Shelter** (`05:40 / 13:40 / 21:40` timetable sign), **Tolvermill Church (1834)** (clock set 4 min fast), **The Schoolroom (1852/2008)** behind church, **Tolvermill General Store & Post Office** (enterable), **Early Shift Cafe** (enterable, open early/late shifts), 6–8 older wood-frame houses (2–3 visibly boarded up with faded "Megacorp Properties" signs). |
| **Festival Fairground & Boat Wharf** | `[-66..-64, -66..-64]` | Directly across the covered bridge on the west/south bank: permanent timber festival pavilion, midway gravel pad, stage deck, festival banner poles (using existing `tolvermill_fest_tall` / `tolvermill_festival_wide` posters), brick-and-timber **wharf shops** (boat rental counter + bait/tackle shop), **covered boat slips**, and 3 boat spawn slots (ferry, aluminum skiff, wooden runabout). |
| **Workers' Row (The Glebe)** | `[-63..-60, -71..-70]` | Compact row of post-2004 modest ranch/two-story commuter houses past the church along `mill_town_link` where Wendwater shift workers live; parked commuter sedans (`<= 6` per square). |

### 3.2 Three Major-Intersection Commercial Outcroppings
Small, grounded Midwest rural crossroads clusters—no urban sprawl, `<= 6` parked cars per square, parallel gravel/paved pull-in aprons so through-traffic on mile roads stays clean:

1. **Lower Wend Crossroads (`[-49..-48, -49..-48]`, `row_-3_1` × `col_-3_1` / near Old Highway & Lower Wend Launch)**
   - **Omni Mart** (enterable convenience store + 8-pump gas canopy + boat-fuel sign)
   - **Wend Bait & Marine Supply** (enterable small shop with outdoor kayak/skiff rack)
   - Gravel truck/boater pull-off lot.
2. **Shift-Road Crossroads (`[-33..-32, -81..-80]`, `row_-5_1` × `col_-2_1`, halfway between Wendwater Labs and Tolvermill)**
   - **Omni Mart** (enterable, 6 pumps, 24-hour shift-change stop)
   - **County Line Auto & Farm Supply** (enterable bay + parts counter)
   - Small gravel turnout where Wendwater shift vans/trucks stop.
3. **West County Corners (`[-81..-80, -49..-48]`, `row_-3_1` × `col_-5_1`, serving west-side farms & rural housing)**
   - **Westside Hardware & Feed** (enterable grain/seed/hardware store—no livestock/cattle branding)
   - **2-Pump Independent Gas & Tire Garage** (enterable service bay)
   - Rural mailbox cluster + county road bulletin board.

### 3.3 Rural Housing, Boat-Dock Homesteads & Farm Zones
- **Upper Wend Boat-Dock Homesteads (`[-92..-68, -88..-70]`, both banks of the Wend above the dam)**
  - **12–16 spaced rural homesteads** (1–2 per occupied riverfront square, never packed suburban rows) built from the modular rural house kit + **private wooden boat docks** (`y <= 1.0 m`), small boathouses, gravel driveways connecting to `old_highway` or `col_-6_1`, and tree-lined creek banks.
- **Lower Wend Boat-Dock Homesteads (`[-60..-30, -64..-36]`, both banks below the falls down toward the Ring)**
  - **14–18 spaced rural homesteads & river cabins** with private timber docks, floating piers, yard sheds, and gravel lanes off `old_highway`, `row_-4_2`, `row_-3_1`, and `col_-3_1`. Direct water route straight down into Port Accord.
- **Family Farms & Orchards (`[-84..-68, -66..-52]`, west/southwest of Tolvermill across the covered bridge)**
  - **4–5 multi-generational family farmsteads**: wood-frame farmhouses, weathered timber barns, grain bins, apple/cherry orchard rows, corn/soy fields, and one **roadside farmstand** along `mill_town_bridge` / `col_-5_1`. Zero cattle or dairy structures.
- **Machine-Farm Belt (`[-28..-12, -86..-76]`, west of Wendwater Laboratories along `row_-5_1`)**
  - Megacorp autonomous agriculture: clean white/teal automated greenhouses, precision crop grids, autonomous tractor/drone charging pads, and the **Wendwater River Water-Intake Station** (fenced pump house + teal-striped Megacorp sign, tying directly into the water-lease lore).
- **Inland Rural Housing Pockets** (scattered along `row_-6_1`, `row_-4_2`, `row_-2_1`, `row_-1_1`, `col_-4_2`, `col_-2_1`, `col_-1_1`)
  - 20–30 low-density rural homes, ranch houses, and small kettle-pond cabin clusters (1–2 homes per selected square, separated by woods, wetlands, and fields) so the county feels lived-in without exceeding draw-call budgets.

---

## 4. Asset, Interior & "No Dead Interiors" Benchmark Roster

Every enterable building must match **Gully's** low-poly procedural pixel-art standard (clean UV/color palette, working hinged/sliding doors, breakable glass where applicable, furnished interior with >= 3 readable props, zero floating meshes).

### 4.1 Enterable Landmark & Commercial Interiors (11 Unique Shells)
1. **Tolvermill General Store & Post Office** — counter, post-office cubbies, grocery shelves (Tolvermill Flour bags, canned goods), tin porch.
2. **Early Shift Cafe** — U-counter, stools, coffee urns, booths, shift-schedule chalkboard.
3. **Tolvermill Mill Porch Shop** — flour sacks, display counter, historic mill photo boards.
4. **Tolvermill Church (1834)** — nave, wooden pews, pulpit, working bell-tower clock face (+4 min).
5. **The Schoolroom (1852/2008)** — single classroom, desks, chalkboard, coat hooks.
6. **Festival Wharf Boat & Bait Shop** — tackle wall, rental counter, life-jacket rack, dockside window.
7. **Omni Mart (Rural Standard)** — reused/standardized enterable convenience shell (checkout counter, beverage coolers, snack aisles, restroom hallway) placed at Lower Wend Crossroads & Shift-Road Crossroads.
8. **Wend Bait & Marine Supply** — rods, marine oil shelves, boat-key pegboard, counter.
9. **County Line Auto & Farm Supply** — parts counter, tire rack, single open service bay.
10. **Westside Hardware & Feed** — seed bags, tool wall, lumber shed overhang.
11. **2-Pump Rural Gas & Tire Garage** — small office + open lift bay.

### 4.2 Modular Rural & Boating Kits (Shared Across 50+ Sites)
- **Rural Homestead Kit (4 house shells × 3 paint/siding variants)**: 1-story ranch, 2-story clapboard farmhouse, A-frame/river cabin, boarded-up Megacorp Properties house. At least 1 in 3 riverfront homesteads uses an enterable interior shell (porch + main room + back deck door to dock).
- **Boating & Dock Kit**:
  - `dock_private_short` (6 m timber pier, `y <= 1.0 m`, cleats, ladder/steps).
  - `dock_private_boathouse` (covered 1-slip timber boathouse).
  - `dock_wharf_covered` (multi-slip festival covered boat slip on brick/timber pilings).
  - `boat_ramp_public` (sloped concrete launch + boarding pier + tie-up posts).
- **Boats (3 types, matching `docs/org/ideas.md`)**:
  - **Passenger River Ferry** (verify/adapt existing `art/data/` ferry asset).
  - **Flat-Bottomed Aluminum Skiff** (new lightweight low-poly boat + physics JSON).
  - **Classic Wooden Runabout** (verify/adapt existing `art/data/` runabout asset).
- **Performance Ceilings (from `oxgate_traps.md`)**:
  - **Parked cars**: `<= 6` vehicles per 100 m square (curb, lots, and driveways combined).
  - **Draw-call budget**: Stay under `4,150` draws in view + shadow pass at every town/crossroads camera.
  - **Earthworks batching**: Batch all river-bank/launch/kettle-pond earthwork edits into Piece 1 before placing block scenes so kept squares are not re-stamped repeatedly.

---

## 5. Disjoint, Non-Overlapping Build Order

Each piece owns a strict set of squares and files—zero overlapping edits, one commit/PR per piece, each gated by its own automated check + D3D12 shot check.

| Piece | Name | Owned Squares / Files | Depends On |
|---|---|---|---|
| **P0** | **NW Baseline & Dam Fix** | R2 junction fix in `country_north_west`; `Q10` (`boatdam` D4) in `core/buoyancy.gd` / `core/held_water.gd` / `motorboat.json`; remove active prison refs on NW `j = -1` border. | None |
| **P1** | **Wend Boating Earthworks & Launches** | River bed/bank grading (`<= -4 m` channel), 3 public boat launches (`[-79, -78]`, `[-65..-64, -66]`, `[-44, -49]`), bridge clearance check (`>= 4.5 m`), kettle-pond depressions. | P0 |
| **P2** | **Tolvermill Core & Workers' Row** | `[-63..-60, -71..-67]` + `[-65, -67]`: Green, Church, Schoolroom, General Store, Cafe, Bus Shelter, boarded-up houses, Workers' Row, walking-only mill bollards. | P1 |
| **P3** | **Fairground, Wharf & Boat Slips** | `[-66..-64, -66..-64]`: Permanent fairground pavilion, midway pad, wharf shops, covered boat slips, 3 boat spawn slots (ferry, skiff, runabout). | P1 |
| **P4** | **Three Major-Intersection Outcroppings** | `[-49..-48, -49..-48]`, `[-33..-32, -81..-80]`, `[-81..-80, -49..-48]`: Both Omni Marts, Bait & Marine, Auto/Farm Supply, Westside Hardware & Gas Garage. Register `carry_ways` where pull-ins meet mile roads. | P0 |
| **P5** | **Upper & Lower Wend Boat-Dock Homesteads** | `[-92..-68, -88..-70]` & `[-60..-30, -64..-36]` (riverfront squares only): 26–34 spaced homesteads with private boat docks & boathouses. | P1 |
| **P6** | **Family Farms, Machine-Farm Belt & Inland Housing** | `[-84..-68, -66..-52]` (family farms/orchards), `[-28..-12, -86..-76]` (machine farms + Wendwater intake), plus inland rural housing squares. | P0 |
| **P7** | **Live Thu–Sat Boat Festival Systems (Phase 2)** | Calendar day-of-week toggle (Thu–Sat tents, festival boats, NPC crowds, works bus schedule `05:40/13:40/21:40`). Isolated from map geometry. | P2, P3 |

---

## 6. Pre-Wired Verification Matrix (`sweep.json` + Host/Guest + D3D12 Views)

### 6.1 Automated Checks to Register in `tools/sweep.json`
1. **`nw_section`** (`python3 tools/check_section.py country_north_west`): `PASS` with 0 R2 failures, 0 road-in-building overlaps, 0 unverified `carry_ways`.
2. **`boatdam`** (existing `Q10` check): `BOATDAM: PASS` D1–D7, 5/5 runs over Tolvermill crest landing afloat, host + guest parity (`--boatdam-break` fails).
3. **`nw_boating`** (new `tools/nw_boating.gd`, host + guest): Launches aluminum skiff & wooden runabout at all 3 public ramps (`[-79, -78]`, `[-65, -66]`, `[-44, -49]`), drives under `row_-3_1` bridge, docks at 3 sampled private homestead docks, swims out onto dock (`y <= 1.0 m`). `--break=lowbridge`, `--break=highdock`, `--break=dryramp`.
4. **`nw_tolvermill_blocks`** (new `tools/make_nw_tolvermill.py`): Verifies `<= 6` parked cars/square, no building overlapping `mill_town_street_*` or `mill_town_bridge`, all 5 civic/commercial doors walkable, American English sign audit (rejects `lorry`, `car park`, `kilometres`, `motorway`, `licence`).
5. **`nw_outcroppings_blocks`** (new `tools/make_nw_outcroppings.py`): Verifies all 3 crossroads clusters clear mile-road lanes, fuel canopies clear truck height, `<= 6` parked cars/square.
6. **`nw_walk_guest`** (host + guest walk & drive tour): Guest walks Tolvermill Green → General Store → Covered Bridge → Fairground Wharf → boards boat → rides to Lower Wend Launch; 0 script errors, 0 parse errors, draw calls `< 4,150`.

### 6.2 Fixed D3D12 Camera Shots (`tools/nw_views.json`)
- `nw01_tolvermill_air`: `from [-6100, 180, -6400]` → `at [-6350, 20, -6750]` (whole village + falls + fairground)
- `nw02_tolvermill_green`: `from [-6200, 1.7, -6820]` → `at [-6250, 2.2, -6880]` (`ground: true`, church clock, bus shelter, store)
- `nw03_fairground_wharf`: `from [-6480, 2.2, -6580]` → `at [-6440, 1.5, -6660]` (`ground: true`, covered slips + boats + bridge)
- `nw04_upper_wend_launch`: `from [-7910, 8.0, -7790]` → `at [-7960, 1.0, -7830]` (public ramp + upstream homestead docks)
- `nw05_lower_wend_homesteads`: `from [-4950, 35, -5350]` → `at [-5150, 2.0, -5600]` (riverfront cabins + private docks)
- `nw06_lower_wend_crossroads`: `from [-4820, 18, -4820]` → `at [-4860, 2.0, -4860]` (Omni Mart + Bait & Marine)
- `nw07_shift_crossroads`: `from [-3210, 18, -8010]` → `at [-3260, 2.0, -8060]` (Omni Mart + Auto/Farm Supply)
- `nw08_machine_farms`: `from [-1800, 45, -8100]` → `at [-1500, 5.0, -8200]` (greenhouses + Wendwater water intake)
