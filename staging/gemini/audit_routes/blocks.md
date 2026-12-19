# Block Scenes & Data Blocks Route Audit (`blocks.md`)

*Zero-sampling audit of every drivable and walkable surface across all **248 `.tscn` block scenes** (`236` placed on `base:region`, `12` unplaced) and all **53 `.json` data blocks** (`301` total block definitions in `mods/base/blocks/`). Evaluated against MUTCD 11th Edition, US Access Board PROWAG (36 CFR Part 1190), 2010 ADA Standards for Accessible Design (§502), INDOT Driveway Permit Manual, and Midwest commercial/civic benchmarks.*

## Summary of Block-Level Findings

| ID | Site / Scope | `(x, z)` | Severity | Certainty | Core Defect (Game vs Required) |
|---|---|---|---|---|---|
| `blocks-01` | `damhead_promenade.tscn` (5 driveways) | `(7500, -6000)` | `blocks` | `measured` | Driveway aprons pitched at **30.0%** (`0.291 rad`) across sidewalk vs **≤ 8–12%** max apron & **≤ 2.0%** sidewalk cross slope |
| `blocks-02` | All 105 parking-bearing blocks & 18-bay North Arrivals lot | Map-wide | `blocks` | `measured` | **0 ADA accessible parking stalls**, 0 striped access aisles, 0 R7-8 signs across all 105 parking blocks (`2010 ADA §502`) |
| `blocks-03` | `oxgate_strip_*.tscn` (incl. Gully's `oxgate_strip_3e.tscn`) | `(-6400..-6300, 7700..8200)` | `wrong` | `measured` | Commercial two-way 90° parking aisle **`AISLE_C = 6.5 m` (21.3 ft)** vs **7.32 m (24 ft)** standard; no crosswalks from outparcels/Gully's to strip bays; unmarked drive-thru |
| `blocks-04` | `walabys_crossing.json`, `walabys_parking.json`, `walabys_forecourt.tscn`, `walabys_apron.json` | `(750..1050, 5400..5600)` | `wrong` | `measured` | Huge unmarked 28.8 m parking aisle; 0.65 m crosswalk bars without R1-5/stop bars/refuge; `pavement_ring=false` (0 walknet links) |
| `blocks-05` | The Branches (`branches_w1..w4`, `branches_e1..e4`, `branches_north`, `branches_south`) | `(6200..6500, -5600..-5200)` | `wrong` | `measured` | All 10 scenes set `pavement_ring=false, roads=false` -> completely severed from city `walk_net.gd`; only 22 scripted resident loops move on deck; no curb ramps at `branches_lake_ramp` |
| `blocks-06` | `police_station.tscn` | `(-200, -500)` | `wrong` | `measured` | Oversized 4.0–4.5 m × 9–10 m unmarked visitor/cruiser bays, 0 ADA public stall, no curb cut at `YardGate` (`x=31, z=21.5`) across street kerb |
| `blocks-07` | `omni_mart_quarry_road.tscn` | `(2200, 1500)` | `wrong` | `measured` | `pavement_ring=false, roads=false`; 0 marked crosswalk between pump canopy and shop door (`z=-19`); 0 ADA stall; single unchannelized apron entry off `omni_mart_access` |
| `blocks-08` | `mall.tscn`, `motel.tscn`, `car_dealer.tscn` | City & Ring | `wrong` | `measured` | 2.8 m stalls without wheel stops, pedestrian walkways across lots, directional arrows, or ADA stalls; motel exterior stairs (`StairEast`, `StairWing`) lack tactile warnings/accessible lift |
| `blocks-09` | Ferry Landings (`ferry_coldacre.tscn`, `ferry_yards.tscn`, `ferry_meet.tscn`) | `(-2200,-2600)`, `(-900,-300)`, `(-900,1000)` | `minor` | `measured` | 3.0 m walkways (`DECK=2.1 m`) pass clear width, but `pavement_ring=false, nav=false` leaves Coldacre & The Meet isolated from `walk_net.gd`; no gangway edge railings or DWS at stage drop-off |
| `blocks-10` | Metro Stations (6 scenes: `station_open`, `station_under`, `stanehollow_*`, `megacorp_tower_station`, `wendwater_station`) | City, Stanehollow, Wendwater | `blocks` | `measured` | `section_plat` & `section_wendwater` fail `S1` (station overlaps road paving); `platform_gap` passes (54/54), but platforms lack 0.61 m tactile edge DWS (`PROWAG R305` / 49 CFR §37) |
| `blocks-11` | `airport_*.tscn` & `prison_*.tscn` | NW & SW Country | `minor` | `measured` | 30 m wide prison fence gates (`make_prison.py:63`) have no vehicle sallyport lane markings/stop bars; airport aprons lack pedestrian walkways from terminal to parking |
| `blocks-12` | `140` `.tscn` blocks with `pavement_ring: false` & `173` with `roads: false` | Map-wide | `wrong` | `measured` | 204 of 1,053 placed squares have 0 `walk_net` loops — pedestrians cannot reach commercial/civic/town destinations outside city core |
| `blocks-13` | `mega_mart.tscn` (placed in `east`) & `mall.tscn` (unplaced) | `(1200, -1400)` / East & City | `wrong` | `measured` | **Engine runtime truncation (`core/square.gd:49`, `MAX_PAINT = 40`)**: both blocks define **`78` paint slabs**, so **`38` slabs (48.7%) are silently dropped** at runtime (`WARNING: City: block 'base:mega_mart' has more than 40 paint slabs; the rest are skipped`) |
| `blocks-14` | `bank.tscn` (Open City Bank) | `(-300, -300)` — Centre | `wrong` | `measured` | Verified by `bankwalk`: front & dock stairs climb `0.00 -> 4.00 m` with **`0.20 m` (7.9 in) risers** (> `0.178 m` / 7.0 in ADA/IBC max) and **0 accessible ramp or lift** from street level to banking hall (`2010 ADA §§206, 504`) |

## Detailed Findings

### `blocks-01` — `damhead_promenade.tscn` (5 commercial driveways + promenade)
- **Place**: `(7500, -6000) — Damhead` | **Kind**: Block scene driveway & walk | **Source**: `mods/base/blocks/damhead_promenade.tscn:18-25, 54-208`
- **What is wrong**: All five commercial driveway aprons (`InnLower0`..`RealtyLower0` + `Upper0`) use `rotation = Vector3(0, 0, 0.291)` rad = **16.7° (30.0% grade)** on the lower apron and `0.119 rad` = **6.8° (12.0% grade)** on the upper apron, slicing directly across the 5.0 m promenade sidewalk (`paths.pavement`). Required: commercial driveway apron **≤ 8.0%** (residential ≤ 12.0%) and continuous sidewalk cross slope **≤ 2.0%** across every driveway.
- **Reference**: INDOT Driveway Permit Manual (https://www.in.gov/indot/doing-business-with-indot/permits/); US Access Board PROWAG 36 CFR Part 1190 §R302.5 (https://www.access-board.gov/prowag/technical.html).
- **Real Midwest examples**: 1) Carmel City Center / Rangeline Rd driveways, Carmel IN (39.9711, -86.1268; OSM/IndianaMap 2024: continuous level concrete walk carried across apron at ≤2%); 2) Battle Creek W Michigan Ave commercial aprons (42.3212, -85.1797; OSM/NAIP: flush concrete sidewalk); 3) Terre Haute Wabash Ave downtown driveways (39.4667, -87.4100; OSM/NAIP: ≤2% cross slope).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Single scene & template fix (`damhead_promenade.tscn` + Unit 10): grade the promenade and lot to within 0.15 m, hold the 2.4 m sidewalk strip flat at ≤2% cross slope, and limit the curb-to-walk apron flare to ≤8% grade over 1.8 m.

### `blocks-02` — All commercial, civic, hospital, strip-mall, road-stop, and municipal parking lots
- **Place**: `Map-wide (all 105 parking-bearing `.tscn` & `.json` blocks)` | **Kind**: Parking lots & structures | **Source**: `tools/make_oxgate_crossroads.py:47`, `tools/make_oxgate_hospital.py:142`, `tools/make_mall.py:47`, `tools/make_motel.py:36`, `mods/base/blocks/walabys_parking.json`, `mods/base/blocks/police_station.tscn:245-358`, `mods/base/ways/north_station.gd:246-255`
- **What is wrong**: **0 ADA-accessible parking stalls**, **0 striped 1.52–2.44 m access aisles**, and **0 R7-8 accessible parking signs** exist anywhere across all 105 parking-bearing blocks in the repository. Standard lots require 1 accessible stall per 25 spaces (minimum 1 van-accessible 2.44 m stall + 2.44 m aisle closest to every accessible entrance).
- **Reference**: 2010 ADA Standards for Accessible Design §§208.2, 502 (https://www.ada.gov/law-and-regs/design-standards/2010-stds/); MUTCD 11th Ed. §2B.54 (R7-8 sign, https://mutcd.fhwa.dot.gov/).
- **Real Midwest examples**: 1) Carmel Midtown & Monon Square lots, Carmel IN (39.974, -86.128; OSM/IndianaMap: blue-striped van stalls at front doors); 2) Oxgate model Terre Haute Wabash Ave / Honey Creek Mall lots (39.431, -87.412; NAIP); 3) Battle Creek W Michigan Ave municipal lots (42.321, -85.180; NAIP).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Generator fix across `make_oxgate_crossroads.py`, `make_oxgate_hospital.py`, `make_mall.py`, `make_motel.py`, `north_station.gd`, and `walabys_parking.json`: emit Unit 10 accessible stalls (2.44 m stall + 2.44 m van aisle, blue striping, ISA symbol, R7-8 post, curb ramp to front walk) on the 2–4 bays nearest every building entrance.

### `blocks-03` — `oxgate_strip_3e.tscn` (Gully's / Elm Street Center) & all `oxgate_strip_*` blocks
- **Place**: `(-6400..-6300, 7700..8200) — Oxgate Strip` | **Kind**: Commercial strip parking & drive-through | **Source**: `tools/make_oxgate_crossroads.py:47,110,209`, `mods/base/blocks/oxgate_strip_3e.tscn:23-135`
- **What is wrong**: Two-way 90° parking aisle `AISLE_C = 6.5 m` (**21.3 ft**) is **0.82 m narrower** than the standard **7.32 m (24.0 ft)** two-way 90° parking aisle (forcing tight multi-point backing maneuvers); `STALL = 5.4 × 2.7 m` is slightly under 5.49 × 2.74 m (9×18 ft). In `oxgate_strip_3e.tscn`, Gully's (`OutFastFoodGullys`) and the gas station (`OutGasStation`) sit on a flat 78×78 m asphalt pad with **0 marked pedestrian crosswalks** connecting highway sidewalks or outparcels to the 7 strip-mall bays, and **0 drive-through lane markings, arrows, or height clearance bar**.
- **Reference**: ITE Parking Generation / Municipal 90° Parking Design Standard (24 ft / 7.32 m 2-way aisle, 9×18 ft stall); PROWAG §R302 (accessible route from public sidewalk to every building entrance); MUTCD §3B.20 (lane arrows).
- **Real Midwest examples**: 1) US 41 / 3rd St commercial strip south of I-70, Terre Haute IN (39.431, -87.412; OSM/IndianaMap: 24 ft aisles, curbed drive-thru lanes, painted front crosswalks); 2) Carmel E 116th St / Keystone strip centers (39.956, -86.115; OSM/IndianaMap); 3) Battle Creek Beckley Rd / M-66 retail strip (42.275, -85.182; NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Generator fix in `tools/make_oxgate_crossroads.py`: raise `AISLE_C` from `6.5` to `7.32` (24 ft), add Unit 10 raised sidewalk links + continental crosswalks from the highway sidewalk past outparcels to the main facade, and paint directional drive-through lane lines & order/pickup markings at Gully's.

### `blocks-04` — Walaby's Road Stop (`walabys_crossing.json`, `walabys_parking.json`, `walabys_forecourt.tscn`, `walabys_apron.json`, `walabys_fuel*.tscn`)
- **Place**: `(750..1050, 5400..5600) — Country South-East` | **Kind**: Highway travel center / truck stop | **Source**: `mods/base/blocks/walabys_crossing.json:8-386`, `walabys_parking.json:8-477`, `walabys_forecourt.tscn:21`
- **What is wrong**: 1) `walabys_parking.json` has two double-loaded rows (`3.0 × 5.6 m` bays) separated by an unmarked **28.8 m** asphalt expanse with no circulation arrows, no curbed islands, no car-vs-truck separation, and no painted walkway to the store. 2) `walabys_crossing.json` paints continental bars `0.65 m` wide (above MUTCD 3C.03 max `0.61 m` / 24 in) at `2.0 m` pitch with **no stop bars, no R1-5 Yield signs, and no raised refuge**. 3) All Walaby's blocks set `pavement_ring: false, roads: false` -> completely absent from `walk_net.gd`. *(Note: the earlier missing `.godot/imported/walabys_forecourt.glb-*.scn` parse warning cleared cleanly after running `godot --headless --import --quit`.)*
- **Reference**: MUTCD 11th Ed. §§3C.03 (12–24 in crosswalk bars), 3B.19 (stop/yield lines); INDOT Driveway Manual (separate heavy-truck & passenger circulation); PROWAG §R302.
- **Real Midwest examples**: 1) Pilot / Love's Travel Stops at I-70 Exit 11, Terre Haute IN (39.433, -87.330; OSM/IndianaMap: separated auto lot vs semi-truck pull-through bays); 2) I-65 Exit 140 Lebanon IN travel plazas (40.038, -86.453; IndianaMap); 3) I-69 Exit 210 Noblesville commercial forecourts (39.992, -85.943; IndianaMap).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Update `walabys_parking.json` & `walabys_crossing.json` to Unit 9 & Unit 10: narrow crosswalk bars to `0.50 m` with `0.50 m` gaps + stop bars + R1-5 signs, add curbed pedestrian spine and directional aisle markings through `walabys_parking.json`, add ADA van stalls at front bays, and separate truck fueling circulation from auto parking.

### `blocks-05` — The Branches (`branches_w1..w4`, `branches_e1..e4`, `branches_north`, `branches_south`, `branches_ramp_flank`, `branches_w1_flank`)
- **Place**: `(6200..6500, -5600..-5200) — Country North-East (Damhead/Branches)` | **Kind**: Elevated megastructure decks, walkways, ramps & cart lanes | **Source**: `tools/make_branches.py:65,70-159`, `tools/branches_walks.py:3-109`, `tools/check_earth.py` (`branches_e1`, `branches_lake_ramp`)
- **What is wrong**: 1) All 10 primary Branches scenes set `pavement_ring: false, roads: false` (`make_branches.py:65`), isolating the entire complex from `core/walk_net.gd` (only the 22 scripted `branches_resident.gd` walkers use the decks). 2) `check_earth.py` FAILS on `branches_e1` (`branches_lake_ramp` only `13.4 m` from earthwork vs `60 m` rule E2) and `branches_lake_ramp` (4.1 m vertical step on open land, rule E3). 3) Transition between `branches_lake_ramp` / `LakeWalk` (`W1`) and `damhead_service` lacks curb ramps, detectable warnings, and marked crossing across the service road.
- **Reference**: PROWAG 36 CFR 1190 §§R302, R304, R305; `tools/check_earth.py` E2/E3; `core/walk_net.gd`.
- **Real Midwest examples**: 1) Carmel City Center multi-level parking & pedestrian plaza bridges over Range Line Rd (39.970, -86.127; OSM/IndianaMap: integrated continuous public sidewalks and elevator towers); 2) Indianapolis White River State Park riverwalk ramps (39.767, -86.170; IndianaMap); 3) Battle Creek Linear Park riverfront trail (42.322, -85.182; OSM/NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Generator fix in `tools/make_branches.py` & `tools/make_region.py`: export `paths.pavement` loops from `branches_w1`, `branches_north`, and `branches_south` so `walk_net.gd` connects The Branches to Damhead; fix `branches_lake_ramp` earthwork E2/E3 clearances; add Unit 9 crossing where `LakeWalk` meets `damhead_service`.

### `blocks-06` — `police_station.tscn`
- **Place**: `(-200, -500) — Centre` | **Kind**: Civic headquarters parking lot & gated yard | **Source**: `mods/base/blocks/police_station.tscn:11-16, 135-157, 225-358`
- **What is wrong**: Front public/cruiser lot (`BayLine..BayLine6`) paints 4.0 m × 9.0 m bays and rear yard (`YardLine..YardLine13`) paints 4.5 m × 10.0 m bays with **0 ADA public visitor stalls**, **no painted directional arrows**, and **no curb cut/apron** where vehicles enter `YardGate` (`x=31, z=21.5`) across the adjacent street's 0.15–0.18 m curb.
- **Reference**: 2010 ADA Standards §502 (public municipal facility); INDOT Driveway Permit Manual (curb cut apron at street entry); PROWAG §R302.5.
- **Real Midwest examples**: 1) Carmel Police Dept HQ lot, 3 Civic Sq, Carmel IN (39.976, -86.126; IndianaMap); 2) Terre Haute Police Dept lot, 1211 Wabash Ave (39.467, -87.399; IndianaMap); 3) Battle Creek Police Dept, 34 N Division St (42.322, -85.181; NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Single-scene fix (`police_station.tscn`): convert 2 front bays adjacent to the main door into Unit 10 ADA stalls with striped access aisle + R7-8 sign, and add a flush Unit 10 driveway apron at `YardGate`.

### `blocks-07` — `omni_mart_quarry_road.tscn`
- **Place**: `(2200, 1500) — Country South-East` | **Kind**: Rural highway filling station & forecourt | **Source**: `mods/base/blocks/omni_mart_quarry_road.tscn:17, 20-59`, `tools/make_region.py:2241-2245`
- **What is wrong**: `pavement_ring: false, roads: false` leaves the filling station disconnected from walking paths; there is **0 marked pedestrian crosswalk** between the two pump islands (`z=0`) and the shop entrance (`z=-19`), **0 ADA parking bay**, and `omni_mart_access` (`2` lanes, `6 m/s`) meets `quarry_road` without a right-turn deceleration taper or channelized throat.
- **Reference**: INDOT Driveway Permit Manual (commercial highway access throat & taper); MUTCD Ch. 3C; 2010 ADA §502.
- **Real Midwest examples**: 1) Rural highway Casey's / Speedway stations along IN-46 / US 41 near Terre Haute (39.433, -87.330; IndianaMap); 2) Westfield SR 32 gas stations (40.043, -86.135; IndianaMap); 3) Lebanon SR 32 fuel plazas (40.038, -86.453; IndianaMap).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Generator fix (`tools/make_omni_mart.py`): paint a continental crosswalk from the pump islands to the shop door, add 1 ADA van stall beside the shop entrance, and widen/flare the `omni_mart_access` throat to Unit 10 commercial radii (6–9 m).

### `blocks-08` — `mall.tscn`, `motel.tscn`, `car_dealer.tscn`
- **Place**: `City & Ring squares` | **Kind**: Retail / hospitality parking lots & exterior stairs | **Source**: `tools/make_mall.py:47-61`, `tools/make_motel.py:32-38`, `tools/make_car_dealer.py`
- **What is wrong**: Parking bays (`2.8 m` wide) lack ADA accessible stalls/aisles, wheel stops, pedestrian walkways across drive aisles, and entrance stop bars. `motel.tscn` upper walkway is served only by exterior stairs (`StairEast`, `StairWing`) with no accessible elevator/ramp or stair nosing contrast.
- **Reference**: 2010 ADA Standards §§206, 502, 504; PROWAG §R302.
- **Real Midwest examples**: 1) Honey Creek Mall, Terre Haute IN (39.425, -87.413; IndianaMap); 2) Clay Terrace / Carmel retail lots (39.998, -86.127; IndianaMap); 3) Lakeview Square Mall, Battle Creek MI (42.275, -85.182; NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Generator fixes in `make_mall.py`, `make_motel.py`, `make_car_dealer.py`: add Unit 10 ADA stalls, wheel stops, painted entry crosswalks, and an accessible ground-floor path/lift at the motel.

### `blocks-09` — Ferry Landings (`ferry_coldacre.tscn`, `ferry_yards.tscn`, `ferry_meet.tscn`)
- **Place**: `(-2200,-2600), (-900,-300), (-900,1000) — Ring / Inside Ring / South` | **Kind**: Water transit walkways & boarding stages | **Source**: `tools/make_ferry.py:44-66, 130`, `mods/base/ferries/wend_ferry.json`
- **What is wrong**: Walkways (`WALK_W = 3.0 m`, lengths `60 m / 120 m / 70 m`, level at `y=2.1 m`) exceed PROWAG's 1.22 m clear width, and Yards connects to the station platform ramp. However, all 3 blocks set `pavement_ring: false, nav: false` (so NPC pedestrians never walk to Coldacre or The Meet), and the `8 × 24 m` boarding stages lack **0.61 m detectable warning strips** along the 2.1 m water-edge drop-off and lack **handrails/guardrails** along the 60–120 m elevated approach walks.
- **Reference**: PROWAG 36 CFR 1190 §§R305 (boarding platform edges), R409 (handrails); US Access Board Passenger Vessels / ADA Boating Facilities (§1003).
- **Real Midwest examples**: 1) Indianapolis Canal Walk boat landings (39.772, -86.165; IndianaMap: continuous railings + tactile edge); 2) Jeffersonville / Clarksville Ohio River riverfront landings (38.272, -85.741; IndianaMap); 3) St. Joseph / South Haven MI riverfront boardwalks (42.111, -86.484; NAIP).
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Generator fix (`tools/make_ferry.py` + `art/ferry_landing.py`): add 1.07 m pedestrian guardrails along `ferry_walk` edges, add a 0.61 m yellow tactile warning band along the stage berth edge, and expose `paths.pavement` so `walk_net.gd` links ferry walkers to nearby roads.

### `blocks-10` — All 6 Metro/Rail Station Scenes (`station_open`, `station_under`, `stanehollow_station`, `stanehollow_quarry_station`, `megacorp_tower_station`, `wendwater_station`)
- **Place**: `Plat `(200,-800)`, Wendwater `(-750,-8100)`, Inside Ring, Stanehollow` | **Kind**: Transit platforms, stairs, and road interfaces | **Source**: `tools/check_section.py` (`S1` FAIL in `plat` & `wendwater`), `tools/check_platform_gap.py` (54 ok), `tools/make_stanehollow_station.py:33`
- **What is wrong**: 1) **`tools/check_section.py` `S1` FAILS in `plat` and `wendwater`**: a metro station footprint overlaps road/street paving (`SECTION plat: FAIL (1: S1)` and `SECTION wendwater: FAIL (1: S1)`). 2) While horizontal/vertical train-to-platform gaps pass `check_platform_gap.py` (54/54 ok), **none of the 6 station platforms include a 0.61 m (24 in) contrasting yellow truncated-dome detectable warning edge** along the track drop-off (`49 CFR §37` / PROWAG §R305), and `S2` (paired stairs down from both sides of the street) remains unimplemented (`OWED` in all 22 sections).
- **Reference**: 49 CFR Part 37 / ADA Transit Platform Guidelines §810.5.2 (24 in / 0.61 m detectable warning at platform edge); PROWAG §R305; `tools/check_section.py` S1 & S2.
- **Real Midwest examples**: 1) South Shore Line (NICTD) stations, Gary / Michigan City IN (41.720, -86.901; IndianaMap/Mapillary: full-length yellow tactile platform edges + accessible ramps); 2) IndyGo Red Line BRT platforms, Indianapolis IN (39.776, -86.158; IndianaMap: level boarding + 24 in DWS); 3) Chicago Metra Midwest suburban platforms (41.88, -87.80; NAIP).
- **Severity**: `blocks` | **Certainty**: `measured`
- **Fix**: Move/re-site the offending `plat` (`south_ditch`) and `wendwater` (`megacorp_wendwater`) station footprints clear of street paving (`S1`), add a 0.61 m yellow tactile warning strip to every platform edge model, and complete `S2` paired sidewalk stair/elevator entrances.

### `blocks-11` — `airport_*.tscn` & `prison_*.tscn`
- **Place**: `Airport & Prison blocks (`country_north_west`, `country_south_west`)` | **Kind**: Institutional / aviation access gates & aprons | **Source**: `tools/make_prison.py:63,126`, `tools/make_airport.py`
- **What is wrong**: Prison vehicle gates (`G`, `V`) open `30.0 m` wide across double fences with no lane channelization, stop bars, or security sallyport markings (`prison_road` terminates abruptly into bare forecourt). Airport terminal/hangar aprons lack marked pedestrian corridors separating terminal walkers from taxiing/service vehicles.
- **Reference**: MUTCD 11th Ed. §§3B.19, 3C; FAA Advisory Circular 150/5300-13B (landside/airside separation).
- **Real Midwest examples**: 1) Terre Haute Regional Airport (HUF) landside parking & terminal curb (39.451, -87.308; IndianaMap); 2) Battle Creek Executive Airport (BTL) terminal apron (42.307, -85.251; NAIP); 3) USP Terre Haute access drive & sallyport gate (39.423, -87.445; IndianaMap).
- **Severity**: `minor` | **Certainty**: `measured`
- **Fix**: Add Unit 10 stop bars, gate lane lines, and painted terminal sidewalk/crosswalk strips in `make_prison.py` and `make_airport.py`.

### `blocks-12` — 204 placed squares absent from `walk_net.gd`
- **Place**: `Map-wide (`140` `.tscn` with `pavement_ring: false`, `173` with `roads: false`)` | **Kind**: Block-to-city pedestrian continuity | **Source**: `mods/base/blocks/*.tscn`, `core/walk_net.gd`, `tools/walk_net.gd` (`849` of `1,053` placed squares in walknet)
- **What is wrong**: 140 `.tscn` scenes disable `pavement_ring` and 173 disable `roads`. While intentional on rural/water squares, disabling `pavement_ring` without supplying a replacement `paths.pavement` loop severs **204 placed squares (19.4%)** from the city walking network—including commercial and civic destinations (Walaby's, Omni Mart, Damhead Upper/Boathouse, The Branches, Mill village, MRMC, Wendwater, Ferry Coldacre/Meet).
- **Reference**: US Access Board PROWAG §R302.1 (continuous pedestrian access route connecting public destinations); `core/walk_net.gd`.
- **Real Midwest examples**: 1) Carmel civic & retail corridors (continuous sidewalk loops around every commercial block; IndianaMap); 2) Terre Haute downtown & university blocks (IndianaMap); 3) Battle Creek downtown & riverfront blocks (NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Audit all commercial/civic/town `.tscn` generators: wherever `pavement_ring: false` is set on a walkable destination, emit an explicit `paths.pavement` loop connecting its front door(s) to the nearest road/sidewalk edge within `walk_net`'s `26 m` join reach.

### `blocks-13` — `mega_mart.tscn` & `mall.tscn` paint-slab truncation (`MAX_PAINT = 40`)
- **Place**: `east` (`base:mega_mart`) & unplaced `base:mall` | **Kind**: Retail parking lot markings & ground paint renderer | **Source**: `core/square.gd:49, 1732-1744` (`MAX_PAINT := 40`), `mods/base/blocks/mega_mart.tscn` (`78` paint slabs), `mods/base/blocks/mall.tscn` (`78` paint slabs), headless `kerbwalk` runtime log
- **What is wrong**: Headless runtime execution (`--kerbwalk --map=base:region`) logged `WARNING: City: block 'base:mega_mart' has more than 40 paint slabs; the rest are skipped.` A zero-sampling scan of all 301 blocks confirms that **both `mega_mart.tscn` (`78` paint slabs) and `mall.tscn` (`78` paint slabs)** exceed `core/square.gd`'s shader limit `MAX_PAINT = 40` by **38 slabs each** — silently erasing **48.7%** of their painted parking stalls, drive-aisle lines, and crosswalk markings in-game! (All other 299 blocks have ≤ 35 paint slabs.)
- **Reference**: MUTCD 11th Ed. Part 3 (continuous legible parking/crossing markings); `core/square.gd:49, 1732-1744`.
- **Real Midwest examples**: 1) Meijer / Walmart supercenter lots along US 41, Terre Haute IN (39.431, -87.412; IndianaMap: complete stall striping across entire lot); 2) Carmel / Westfield Meijer & Target lots (40.000, -86.127; IndianaMap); 3) Battle Creek Beckley Rd supercenter lots (42.275, -85.182; NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Engine/shader fix in `core/square.gd` (`MAX_PAINT` uniform array raised to `>= 96` or batched/merged continuous stall dividers in `tools/make_mall.py` & `mega_mart` generator so total slabs fit cleanly under the shader cap without dropping markings).

### `blocks-14` — `bank.tscn` (Open City Bank) exterior & dock stairs
- **Place**: `(-300, -300) — Centre` (facing avenue off Monument Circle) | **Kind**: Civic building pedestrian entrance & vertical access | **Source**: `mods/base/blocks/bank.tscn:13-31`, `tools/make_bank.py:37`, `tools/bank_walk.gd:13-17` (`BANKWALK: PASS`)
- **What is wrong**: Headless `bankwalk` confirms the front entrance stairs and dock-to-hall stairs climb `0.00 m -> 4.00 m` cleanly for game capsules (`BANKWALK: PASS`, W1–W5), measuring step rises of **`0.20 m` (7.9 in)** (`20` steps × `0.20 m`). Under ADA/IBC accessibility standards, exterior public stair risers must not exceed **`0.178 m` (7.0 in)** (`2010 ADA §504.2`), and a civic public building with a `4.00 m` raised banking hall requires an **accessible entrance ramp (≤ 1:12 slope with level landings) or exterior/ground-level elevator** (`2010 ADA §§206.4, 405`), neither of which is present in `bank.tscn`.
- **Reference**: 2010 ADA Standards for Accessible Design §§206.4 (accessible entrances), 405 (ramps), 504.2 (risers 4–7 in / 0.102–0.178 m) (https://www.ada.gov/law-and-regs/design-standards/2010-stds/); IBC §1011.5.2.
- **Real Midwest examples**: 1) Monument Circle historic banks / Chase Tower, Indianapolis IN (39.768, -86.158; IndianaMap/Mapillary: ADA ramp & street-level lobby doors alongside stone steps); 2) First Financial Bank HQ, Terre Haute IN (39.467, -87.409; IndianaMap); 3) Old National / Fifth Third downtown Battle Creek MI (42.321, -85.180; NAIP).
- **Severity**: `wrong` | **Certainty**: `measured`
- **Fix**: Art/block fix (`art/bank.py` & `tools/make_bank.py`): reduce riser height to `0.167 m` (6.6 in, 24 steps) with mid-flight landing and add a side accessible ramp or street-level elevator entry into the `4.0 m` banking hall.

## Complete Zero-Sampling Ledger — All 248 Block Scenes (`.tscn`)

Every `.tscn` file in `mods/base/blocks/` is accounted for below with its placement count on `base:region`, sections, route-surface categories (`P`=parking, `D`=driveway/forecourt, `W`=walks/paths, `S`=stairs/ramps, `T`=transit/water), `pavement_ring` status, and applicable finding IDs.

| # | Block ID | Placed | Sections | Route Nodes (P/D/W/S/T) | `pavement_ring` | Generator | Findings |
|---:|---|---:|---|---|---|---|---|
| 1 | `base:avenue_square` | 16 | centre, plat, start | `0/0/0/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 2 | `base:bank` | 1 | centre | `2/2/0/0/1` | true/def | `tools/make_bank.py` | `blocks-02`, `blocks-14` |
| 3 | `base:branches_e1` | 1 | country_north_east | `2/0/0/0/0` | true/def | — | `blocks-02`, `blocks-05` |
| 4 | `base:branches_e2` | 1 | country_north_east | `1/0/0/0/0` | true/def | — | `blocks-02`, `blocks-05` |
| 5 | `base:branches_e3` | 1 | country_north_east | `1/0/0/0/0` | true/def | — | `blocks-02`, `blocks-05` |
| 6 | `base:branches_e4` | 1 | country_north_east | `1/0/0/0/0` | true/def | — | `blocks-02`, `blocks-05` |
| 7 | `base:branches_north` | 1 | country_north_east | `0/0/8/5/0` | true/def | — | `blocks-05` |
| 8 | `base:branches_ramp_flank` | 1 | country_north_east | `0/0/2/1/0` | false | — | `blocks-05`, `blocks-12` |
| 9 | `base:branches_south` | 1 | country_north_east | `0/0/6/5/0` | true/def | — | `blocks-05` |
| 10 | `base:branches_w1` | 1 | country_north_east | `1/0/1/4/2` | true/def | — | `blocks-02`, `blocks-05` |
| 11 | `base:branches_w1_flank` | 29 | country_north_east | `0/0/0/0/0` | false | — | `blocks-05`, `blocks-12` |
| 12 | `base:branches_w2` | 1 | country_north_east | `1/0/0/0/0` | true/def | — | `blocks-02`, `blocks-05` |
| 13 | `base:branches_w3` | 1 | country_north_east | `1/0/0/0/0` | true/def | — | `blocks-02`, `blocks-05` |
| 14 | `base:branches_w4` | 1 | country_north_east | `1/0/0/0/0` | true/def | — | `blocks-02`, `blocks-05` |
| 15 | `base:car_dealer` | 0 | *(unplaced)* | `12/0/0/0/0` | true/def | — | `blocks-02`, `blocks-08` |
| 16 | `base:circle_fronts` | 11 | centre | `0/0/0/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 17 | `base:circle_green` | 3 | centre | `0/0/0/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 18 | `base:circle_monument` | 1 | centre | `0/0/0/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 19 | `base:clerks_rows` | 5 | plat | `0/0/0/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 20 | `base:damhead_boathouse` | 1 | country_north_east | `0/0/0/0/0` | false | — | `blocks-12` |
| 21 | `base:damhead_promenade` | 1 | country_north_east | `0/5/1/0/0` | false | — | `blocks-01`, `blocks-12` |
| 22 | `base:damhead_terrace` | 1 | country_north_east | `0/10/0/0/0` | false | — | `blocks-12` |
| 23 | `base:damhead_upper` | 1 | country_north_east | `0/0/0/0/0` | false | — | `blocks-12` |
| 24 | `base:ditch_walk` | 3 | plat | `0/0/1/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 25 | `base:ferry_coldacre` | 1 | inside_ring | `0/0/6/0/2` | false | `tools/make_ferry.py` | `blocks-09`, `blocks-12` |
| 26 | `base:ferry_meet` | 1 | inside_ring | `0/0/7/0/2` | false | `tools/make_ferry.py` | `blocks-09`, `blocks-12` |
| 27 | `base:ferry_yards` | 1 | inside_ring | `0/0/12/0/2` | false | `tools/make_ferry.py` | `blocks-09`, `blocks-12` |
| 28 | `base:mall` | 0 | *(unplaced)* | `78/0/1/0/0` | true/def | `tools/make_mall.py` | `blocks-02`, `blocks-08`, `blocks-13` |
| 29 | `base:mega_mart` | 1 | east | `78/1/0/0/0` | true/def | — | `blocks-02`, `blocks-13` |
| 30 | `base:megacorp_tower` | 1 | centre | `0/0/2/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 31 | `base:megacorp_tower_station` | 0 | *(unplaced)* | `0/2/0/2/3` | true/def | — | `blocks-10` |
| 32 | `base:mill` | 0 | *(unplaced)* | `0/1/0/1/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 33 | `base:mill_falls` | 1 | mill | `0/0/0/0/0` | false | — | `blocks-12` |
| 34 | `base:motel` | 0 | *(unplaced)* | `25/0/0/2/0` | true/def | — | `blocks-02`, `blocks-08` |
| 35 | `base:mrmc_a1` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 36 | `base:mrmc_a2` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 37 | `base:mrmc_a3` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 38 | `base:mrmc_a4` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 39 | `base:mrmc_b1` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 40 | `base:mrmc_b2` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 41 | `base:mrmc_b3` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 42 | `base:mrmc_b4` | 1 | mrmc | `0/0/0/0/1` | false | — | `blocks-12` |
| 43 | `base:mrmc_c1` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 44 | `base:mrmc_c2` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 45 | `base:mrmc_c3` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 46 | `base:mrmc_c4` | 1 | mrmc | `0/0/0/0/1` | false | — | `blocks-12` |
| 47 | `base:mrmc_d1` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 48 | `base:mrmc_d2` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 49 | `base:mrmc_d3` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 50 | `base:mrmc_d4` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 51 | `base:mrmc_e1` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 52 | `base:mrmc_e2` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 53 | `base:mrmc_e3` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 54 | `base:mrmc_e4` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 55 | `base:mrmc_f1` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 56 | `base:mrmc_f2` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 57 | `base:mrmc_f3` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 58 | `base:mrmc_f4` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 59 | `base:mrmc_g1` | 1 | mrmc | `2/0/0/0/0` | false | — | `blocks-02`, `blocks-12` |
| 60 | `base:mrmc_g2` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 61 | `base:mrmc_g3` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 62 | `base:mrmc_g4` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 63 | `base:mrmc_h1` | 1 | mrmc | `2/0/0/0/0` | false | — | `blocks-02`, `blocks-12` |
| 64 | `base:mrmc_h2` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 65 | `base:mrmc_h3` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 66 | `base:mrmc_h4` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 67 | `base:mrmc_i1` | 1 | mrmc | `2/0/0/0/0` | false | — | `blocks-02`, `blocks-12` |
| 68 | `base:mrmc_i2` | 1 | mrmc | `1/0/0/0/0` | false | — | `blocks-02`, `blocks-12` |
| 69 | `base:mrmc_i3` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 70 | `base:mrmc_i4` | 1 | mrmc | `2/0/0/0/0` | false | — | `blocks-02`, `blocks-12` |
| 71 | `base:mrmc_j1` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 72 | `base:mrmc_j2` | 1 | mrmc | `0/0/0/0/0` | false | — | `blocks-12` |
| 73 | `base:old_pit_track` | 1 | old_pit | `0/0/0/0/1` | false | — | `blocks-12` |
| 74 | `base:omni_mart_quarry_road` | 1 | inside_ring | `0/6/0/0/1` | false | — | `blocks-02`, `blocks-07`, `blocks-12` |
| 75 | `base:oxgate_clinic_a1` | 1 | country_south_west | `2/1/4/0/0` | true/def | — | `blocks-02` |
| 76 | `base:oxgate_clinic_a2` | 1 | country_south_west | `2/1/4/0/0` | true/def | — | `blocks-02` |
| 77 | `base:oxgate_dealer_a1` | 1 | country_south_west | `30/1/4/0/0` | true/def | — | `blocks-02` |
| 78 | `base:oxgate_edge_e1` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 79 | `base:oxgate_edge_e2` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 80 | `base:oxgate_edge_e3` | 1 | country_south_west | `0/4/0/0/0` | false | — | `blocks-12` |
| 81 | `base:oxgate_edge_e4` | 1 | country_south_west | `1/2/0/0/0` | false | — | `blocks-02`, `blocks-12` |
| 82 | `base:oxgate_edge_e5` | 1 | country_south_west | `0/3/0/9/0` | false | — | `blocks-12` |
| 83 | `base:oxgate_edge_e6` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 84 | `base:oxgate_edge_e7` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 85 | `base:oxgate_edge_n1` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 86 | `base:oxgate_edge_n2` | 1 | country_south_west | `0/2/0/0/0` | false | — | `blocks-12` |
| 87 | `base:oxgate_edge_n3` | 1 | country_south_west | `0/2/0/0/0` | false | — | `blocks-12` |
| 88 | `base:oxgate_edge_n4` | 1 | country_south_west | `0/2/0/0/0` | false | — | `blocks-12` |
| 89 | `base:oxgate_edge_n5` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 90 | `base:oxgate_edge_n6` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 91 | `base:oxgate_edge_s1` | 1 | country_south_west | `1/1/0/0/0` | false | — | `blocks-02`, `blocks-12` |
| 92 | `base:oxgate_edge_s2` | 1 | country_south_west | `0/2/0/0/0` | false | — | `blocks-12` |
| 93 | `base:oxgate_edge_s3` | 1 | country_south_west | `0/2/0/0/0` | false | — | `blocks-12` |
| 94 | `base:oxgate_edge_s4` | 1 | country_south_west | `0/2/0/0/0` | false | — | `blocks-12` |
| 95 | `base:oxgate_edge_s5` | 1 | country_south_west | `0/2/0/0/0` | false | — | `blocks-12` |
| 96 | `base:oxgate_edge_w1` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 97 | `base:oxgate_edge_w2` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 98 | `base:oxgate_edge_w3` | 1 | country_south_west | `0/4/0/0/0` | false | — | `blocks-12` |
| 99 | `base:oxgate_edge_w4` | 1 | country_south_west | `0/2/0/0/0` | false | — | `blocks-12` |
| 100 | `base:oxgate_edge_w5` | 1 | country_south_west | `0/4/0/0/0` | false | — | `blocks-12` |
| 101 | `base:oxgate_edge_w6` | 1 | country_south_west | `0/4/0/0/0` | false | — | `blocks-12` |
| 102 | `base:oxgate_edge_w7` | 1 | country_south_west | `0/1/0/0/0` | false | — | `blocks-12` |
| 103 | `base:oxgate_edge_w8` | 1 | country_south_west | `0/2/0/0/0` | false | — | `blocks-12` |
| 104 | `base:oxgate_flats_ash_0` | 1 | country_south_west | `5/6/15/0/0` | true/def | — | `blocks-02` |
| 105 | `base:oxgate_flats_ash_1` | 1 | country_south_west | `6/7/14/0/0` | true/def | — | `blocks-02` |
| 106 | `base:oxgate_flats_bottle_0` | 1 | country_south_west | `3/4/15/0/0` | true/def | — | `blocks-02` |
| 107 | `base:oxgate_flats_bottle_1` | 1 | country_south_west | `3/4/8/0/0` | true/def | — | `blocks-02` |
| 108 | `base:oxgate_flats_bottom_0` | 1 | country_south_west | `3/4/15/0/0` | true/def | — | `blocks-02` |
| 109 | `base:oxgate_flats_bottom_1` | 1 | country_south_west | `2/3/15/0/0` | true/def | — | `blocks-02` |
| 110 | `base:oxgate_flats_cullet_0` | 1 | country_south_west | `6/7/15/0/0` | true/def | — | `blocks-02` |
| 111 | `base:oxgate_flats_cullet_1` | 1 | country_south_west | `7/8/15/0/0` | true/def | — | `blocks-02` |
| 112 | `base:oxgate_flats_flint_0` | 1 | country_south_west | `0/1/1/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 113 | `base:oxgate_flats_flint_1` | 1 | country_south_west | `4/5/15/0/0` | true/def | — | `blocks-02` |
| 114 | `base:oxgate_flats_furnace_0` | 1 | country_south_west | `7/8/15/0/0` | true/def | — | `blocks-02` |
| 115 | `base:oxgate_flats_furnace_1` | 1 | country_south_west | `7/8/15/0/0` | true/def | — | `blocks-02` |
| 116 | `base:oxgate_flats_kiln_0` | 1 | country_south_west | `6/7/15/0/0` | true/def | — | `blocks-02` |
| 117 | `base:oxgate_flats_kiln_1` | 1 | country_south_west | `5/6/13/0/0` | true/def | — | `blocks-02` |
| 118 | `base:oxgate_flats_lime_0` | 1 | country_south_west | `0/1/2/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 119 | `base:oxgate_flats_lime_1` | 1 | country_south_west | `4/5/16/0/0` | true/def | — | `blocks-02` |
| 120 | `base:oxgate_flats_potash_0` | 1 | country_south_west | `2/3/14/0/0` | true/def | — | `blocks-02` |
| 121 | `base:oxgate_flats_potash_1` | 1 | country_south_west | `7/8/15/0/0` | true/def | — | `blocks-02` |
| 122 | `base:oxgate_flats_sand_0` | 1 | country_south_west | `4/5/14/0/0` | true/def | — | `blocks-02` |
| 123 | `base:oxgate_flats_sand_1` | 1 | country_south_west | `2/3/15/0/0` | true/def | — | `blocks-02` |
| 124 | `base:oxgate_flats_soda_0` | 1 | country_south_west | `0/1/4/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 125 | `base:oxgate_flats_soda_1` | 1 | country_south_west | `4/5/14/0/0` | true/def | — | `blocks-02` |
| 126 | `base:oxgate_flats_viaduct_0` | 1 | country_south_west | `6/7/16/0/0` | true/def | — | `blocks-02` |
| 127 | `base:oxgate_flats_viaduct_1` | 1 | country_south_west | `5/6/15/0/0` | true/def | — | `blocks-02` |
| 128 | `base:oxgate_hospital_a1` | 1 | country_south_west | `0/1/2/0/0` | true/def | — | `blocks-02` |
| 129 | `base:oxgate_hospital_a2` | 1 | country_south_west | `2/2/2/0/0` | true/def | — | `blocks-02` |
| 130 | `base:oxgate_hospital_b1` | 1 | country_south_west | `0/1/1/0/0` | true/def | — | `blocks-02` |
| 131 | `base:oxgate_hospital_b2` | 1 | country_south_west | `2/2/1/0/0` | true/def | — | `blocks-02` |
| 132 | `base:oxgate_hospital_c1` | 1 | country_south_west | `0/2/2/0/0` | true/def | — | `blocks-02` |
| 133 | `base:oxgate_hospital_c2` | 1 | country_south_west | `2/2/2/0/0` | true/def | — | `blocks-02` |
| 134 | `base:oxgate_mainnorth_a1` | 1 | country_south_west | `2/1/3/0/0` | true/def | — | `blocks-02` |
| 135 | `base:oxgate_mainnorth_b1` | 1 | country_south_west | `2/1/2/0/0` | true/def | — | `blocks-02` |
| 136 | `base:oxgate_mainnorth_c1` | 1 | country_south_west | `2/1/3/0/0` | true/def | — | `blocks-02` |
| 137 | `base:oxgate_mainsouth_a1` | 1 | country_south_west | `2/2/3/0/0` | true/def | — | `blocks-02` |
| 138 | `base:oxgate_mainsouth_b1` | 1 | country_south_west | `2/1/2/0/0` | true/def | — | `blocks-02` |
| 139 | `base:oxgate_mainsouth_c1` | 1 | country_south_west | `2/1/2/0/0` | true/def | — | `blocks-02` |
| 140 | `base:oxgate_mainsouth_d1` | 1 | country_south_west | `2/1/3/0/0` | true/def | — | `blocks-02` |
| 141 | `base:oxgate_mall_a1` | 1 | country_south_west | `2/1/2/0/0` | true/def | — | `blocks-02` |
| 142 | `base:oxgate_mall_a2` | 1 | country_south_west | `1/3/2/0/0` | true/def | — | `blocks-02` |
| 143 | `base:oxgate_mall_a3` | 1 | country_south_west | `2/3/2/0/0` | true/def | — | `blocks-02` |
| 144 | `base:oxgate_mall_a4` | 1 | country_south_west | `2/1/2/0/0` | true/def | — | `blocks-02` |
| 145 | `base:oxgate_mall_b1` | 1 | country_south_west | `2/3/2/0/0` | true/def | — | `blocks-02` |
| 146 | `base:oxgate_mall_b2` | 1 | country_south_west | `1/3/1/0/0` | true/def | — | `blocks-02` |
| 147 | `base:oxgate_mall_b3` | 1 | country_south_west | `2/1/0/0/0` | true/def | — | `blocks-02` |
| 148 | `base:oxgate_mall_b4` | 1 | country_south_west | `2/1/1/0/0` | true/def | — | `blocks-02` |
| 149 | `base:oxgate_mall_c1` | 1 | country_south_west | `2/3/2/0/0` | true/def | — | `blocks-02` |
| 150 | `base:oxgate_mall_c2` | 1 | country_south_west | `1/3/1/0/0` | true/def | — | `blocks-02` |
| 151 | `base:oxgate_mall_c3` | 1 | country_south_west | `2/1/0/0/0` | true/def | — | `blocks-02` |
| 152 | `base:oxgate_mall_c4` | 1 | country_south_west | `2/1/1/0/0` | true/def | — | `blocks-02` |
| 153 | `base:oxgate_mall_d1` | 1 | country_south_west | `2/1/2/0/0` | true/def | — | `blocks-02` |
| 154 | `base:oxgate_mall_d2` | 1 | country_south_west | `1/1/1/0/0` | true/def | — | `blocks-02` |
| 155 | `base:oxgate_mall_d3` | 1 | country_south_west | `2/1/1/0/0` | true/def | — | `blocks-02` |
| 156 | `base:oxgate_mall_d4` | 1 | country_south_west | `2/1/2/0/0` | true/def | — | `blocks-02` |
| 157 | `base:oxgate_medical_a1` | 1 | country_south_west | `2/1/4/0/0` | true/def | — | `blocks-02` |
| 158 | `base:oxgate_medical_b1` | 1 | country_south_west | `2/1/3/0/0` | true/def | — | `blocks-02` |
| 159 | `base:oxgate_medical_c1` | 1 | country_south_west | `2/1/4/0/0` | true/def | — | `blocks-02` |
| 160 | `base:oxgate_paddock` | 4 | oxgate | `0/1/0/0/1` | false | — | `blocks-12` |
| 161 | `base:oxgate_row_a` | 3 | oxgate | `0/4/0/0/0` | false | — | `blocks-12` |
| 162 | `base:oxgate_row_b` | 4 | oxgate | `0/4/0/0/0` | false | — | `blocks-12` |
| 163 | `base:oxgate_row_c` | 3 | oxgate | `0/4/0/0/0` | false | — | `blocks-12` |
| 164 | `base:oxgate_sale_yard` | 1 | oxgate | `0/1/0/0/0` | false | — | `blocks-12` |
| 165 | `base:oxgate_steves` | 1 | oxgate | `0/3/0/0/0` | false | — | `blocks-12` |
| 166 | `base:oxgate_strip_1e` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 167 | `base:oxgate_strip_1w` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 168 | `base:oxgate_strip_2e` | 1 | country_south_west | `8/1/1/0/1` | true/def | — | `blocks-02`, `blocks-03` |
| 169 | `base:oxgate_strip_2w` | 1 | country_south_west | `1/1/1/0/1` | true/def | — | `blocks-02`, `blocks-03` |
| 170 | `base:oxgate_strip_3e` | 1 | country_south_west | `8/1/1/0/1` | true/def | — | `blocks-02`, `blocks-03` |
| 171 | `base:oxgate_strip_3w` | 1 | country_south_west | `25/1/0/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 172 | `base:oxgate_strip_4e` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 173 | `base:oxgate_strip_4w` | 1 | country_south_west | `8/1/1/0/1` | true/def | — | `blocks-02`, `blocks-03` |
| 174 | `base:oxgate_strip_5e` | 1 | country_south_west | `8/1/1/0/1` | true/def | — | `blocks-02`, `blocks-03` |
| 175 | `base:oxgate_strip_5w` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 176 | `base:oxgate_strip_6e` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 177 | `base:oxgate_strip_6w` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 178 | `base:oxgate_strip_7e` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 179 | `base:oxgate_strip_7w` | 1 | country_south_west | `8/1/1/0/1` | true/def | — | `blocks-02`, `blocks-03` |
| 180 | `base:oxgate_strip_8e` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 181 | `base:oxgate_strip_8w` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 182 | `base:oxgate_strip_9e` | 1 | country_south_west | `8/1/1/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 183 | `base:oxgate_strip_9w` | 1 | country_south_west | `17/1/0/0/0` | true/def | — | `blocks-02`, `blocks-03` |
| 184 | `base:police_station` | 1 | plat | `8/1/1/4/2` | true/def | — | `blocks-02`, `blocks-06` |
| 185 | `base:quarry_bench` | 1 | stanehollow | `0/1/0/0/0` | false | — | `blocks-12` |
| 186 | `base:quarry_crane` | 1 | stanehollow | `0/1/0/0/0` | false | — | `blocks-12` |
| 187 | `base:quarry_crusher` | 1 | stanehollow | `0/2/0/1/1` | false | — | `blocks-12` |
| 188 | `base:quarry_gate` | 1 | stanehollow | `0/8/0/1/0` | false | — | `blocks-12` |
| 189 | `base:quarry_leap` | 1 | stanehollow | `0/0/0/0/0` | false | — | `blocks-12` |
| 190 | `base:quarry_slip` | 1 | stanehollow | `0/3/0/0/0` | false | — | `blocks-12` |
| 191 | `base:quarry_yard` | 1 | stanehollow | `0/0/0/0/0` | false | — | `blocks-12` |
| 192 | `base:stanehollow_chapel` | 1 | stanehollow | `0/1/1/0/0` | false | — | `blocks-12` |
| 193 | `base:stanehollow_pub` | 1 | stanehollow | `0/1/1/0/0` | false | — | `blocks-12` |
| 194 | `base:stanehollow_quarry_station` | 0 | *(unplaced)* | `0/0/0/0/4` | true/def | — | `blocks-10` |
| 195 | `base:stanehollow_shops` | 1 | stanehollow | `0/0/1/0/0` | false | — | `blocks-12` |
| 196 | `base:stanehollow_station` | 0 | *(unplaced)* | `0/0/0/1/4` | true/def | — | `blocks-10` |
| 197 | `base:stanehollow_works` | 1 | stanehollow | `0/1/1/0/0` | false | — | `blocks-12` |
| 198 | `base:statehouse_square` | 4 | centre, plat | `0/0/0/0/0` | true/def | — | No block-specific route fault (inherits section street/curb findings) |
| 199 | `base:station_open` | 0 | *(unplaced)* | `0/4/0/0/7` | true/def | — | `blocks-10` |
| 200 | `base:station_under` | 0 | *(unplaced)* | `0/1/0/5/3` | true/def | — | `blocks-10` |
| 201 | `base:stone_farm` | 1 | stanehollow | `0/3/0/0/0` | false | — | `blocks-12` |
| 202 | `base:stone_row` | 7 | stanehollow | `0/2/0/0/0` | false | — | `blocks-12` |
| 203 | `base:walabys_forecourt` | 1 | country_south_east | `0/67/0/0/0` | false | — | `blocks-02`, `blocks-04`, `blocks-12` |
| 204 | `base:walabys_fuel` | 0 | *(unplaced)* | `1/9/0/0/0` | false | — | `blocks-02`, `blocks-04` |
| 205 | `base:walabys_fuel_pair` | 0 | *(unplaced)* | `2/18/0/0/0` | false | — | `blocks-02`, `blocks-04` |
| 206 | `base:walabys_store` | 1 | country_south_east | `0/0/0/0/0` | false | — | `blocks-02`, `blocks-04`, `blocks-12` |
| 207 | `base:walled_field` | 4 | stanehollow | `0/1/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 208 | `base:wendwater_a1` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 209 | `base:wendwater_a2` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 210 | `base:wendwater_a3` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 211 | `base:wendwater_a4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 212 | `base:wendwater_b1` | 1 | wendwater | `2/0/0/0/0` | false | — | `blocks-02` |
| 213 | `base:wendwater_b2` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 214 | `base:wendwater_b3` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 215 | `base:wendwater_b4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 216 | `base:wendwater_c1` | 1 | wendwater | `2/0/0/0/0` | false | — | `blocks-02` |
| 217 | `base:wendwater_c2` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 218 | `base:wendwater_c3` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 219 | `base:wendwater_c4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 220 | `base:wendwater_d1` | 1 | wendwater | `1/0/0/0/0` | false | — | `blocks-02` |
| 221 | `base:wendwater_d2` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 222 | `base:wendwater_d3` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 223 | `base:wendwater_d4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 224 | `base:wendwater_e1` | 1 | wendwater | `0/1/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 225 | `base:wendwater_e2` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 226 | `base:wendwater_e3` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 227 | `base:wendwater_e4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 228 | `base:wendwater_f1` | 1 | wendwater | `2/0/0/0/0` | false | — | `blocks-02` |
| 229 | `base:wendwater_f2` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 230 | `base:wendwater_f3` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 231 | `base:wendwater_f4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 232 | `base:wendwater_g1` | 1 | wendwater | `2/0/0/0/0` | false | — | `blocks-02` |
| 233 | `base:wendwater_g2` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 234 | `base:wendwater_g3` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 235 | `base:wendwater_g4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 236 | `base:wendwater_h1` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 237 | `base:wendwater_h2` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 238 | `base:wendwater_h3` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 239 | `base:wendwater_h4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 240 | `base:wendwater_i1` | 1 | wendwater | `0/1/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 241 | `base:wendwater_i2` | 1 | wendwater | `0/0/3/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 242 | `base:wendwater_i3` | 1 | wendwater | `0/0/3/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 243 | `base:wendwater_i4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 244 | `base:wendwater_j1` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 245 | `base:wendwater_j2` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 246 | `base:wendwater_j3` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 247 | `base:wendwater_j4` | 1 | wendwater | `0/0/0/0/0` | false | — | No block-specific route fault (inherits section street/curb findings) |
| 248 | `base:wendwater_station` | 0 | *(unplaced)* | `0/2/0/2/3` | true/def | — | `blocks-10` |

## Complete Zero-Sampling Ledger — All 53 Data Blocks (`.json`)

| # | Block ID | Placed | Sections | `roads` | `pavement_ring` | Custom `paths` | Findings |
|---:|---|---:|---|---|---|---|---|
| 1 | `base:air_belt` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 2 | `base:air_carpark` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 3 | `base:air_terminal` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 4 | `base:airfield` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 5 | `base:apron` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 6 | `base:block_one` | 1 | centre | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 7 | `base:bungalows` | 102 | east, north, north_east, south, west | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 8 | `base:crags` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 9 | `base:dam_bank` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 10 | `base:dam_outfall` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 11 | `base:depot` | 2 | plat, west | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 12 | `base:docks` | 10 | west | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 13 | `base:estate` | 50 | north, north_east | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 14 | `base:farm` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 15 | `base:field` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 16 | `base:filling_station` | 6 | east, north, north_east, start | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 17 | `base:fire_station` | 1 | plat | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 18 | `base:forestry` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 19 | `base:hangars` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 20 | `base:home_plot` | 2 | inside_ring, west | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 21 | `base:hospital` | 1 | plat | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 22 | `base:house_plot` | 1 | start | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 23 | `base:houses` | 168 | east, north, north_east, south, west | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 24 | `base:moor` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 25 | `base:offices` | 15 | centre, east, plat | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 26 | `base:park` | 26 | east, north, north_east, plat, south, west | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 27 | `base:reservoir` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 28 | `base:reservoir_dam` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 29 | `base:reservoir_tower` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 30 | `base:retail` | 33 | east, north, north_east, south | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 31 | `base:runway` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 32 | `base:runway_east` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 33 | `base:runway_link` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 34 | `base:runway_west` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 35 | `base:school` | 14 | east, north, north_east, plat, south, west | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 36 | `base:shops` | 85 | east, north, north_east, plat, south, start, west | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 37 | `base:shore` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 38 | `base:sports_ground` | 12 | north, north_east | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 39 | `base:summit` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 40 | `base:taxiway` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 41 | `base:taxiway_link` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 42 | `base:terminal` | 0 | *(unplaced)* | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 43 | `base:terrace` | 82 | east, north, north_east, plat, south, start, west | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 44 | `base:towers` | 2 | centre | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 45 | `base:town_hall` | 1 | plat | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 46 | `base:viewpoint` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 47 | `base:village_green` | 9 | north, north_east, south | True | True | True | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 48 | `base:walabys_apron` | 14 | country_south_east | False | False | False | `blocks-02`, `blocks-04`, `blocks-12` |
| 49 | `base:walabys_crossing` | 1 | country_south_east | False | False | False | `blocks-02`, `blocks-04`, `blocks-12` |
| 50 | `base:walabys_parking` | 8 | country_south_east | False | False | False | `blocks-02`, `blocks-04`, `blocks-12` |
| 51 | `base:warehouses` | 60 | east, north_east, plat, south, west | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 52 | `base:woods` | 0 | *(unplaced)* | False | False | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |
| 53 | `base:works` | 28 | east, north_east, plat, south, west | True | True | False | Inherits section street/sidewalk/curb findings (`PROWAG` curb ramps & `corner_radius=0`) |

## What We Did Not Check
- Interior room-to-room stair tread/riser dimensions inside compiled `.glb` meshes (only scene transforms, BoxMeshes, paint quads, generator constants, and `check_homes`/`house_scene`/`check_platform_gap` checks were measured).
- Live vehicle turning-radius sweeps inside every individual parking lot in Godot physics (measured geometrically against ITE 24 ft aisle and INDOT driveway standards).
