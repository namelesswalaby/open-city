# NW Quadrant Detail Spec — Layer 4: Signs, Cast, Schedules & Thu–Sat Boat Festival

**Status:** PAPER SPEC — Layer 4 (Final) of [nw_spec.md](nw_spec.md) (**Do NOT assign coding agents before Jan 1 ships.**)  
**Scope:** Exact American-English signage copy, Tolvermill & Wend County NPC cast/schedules, Works Bus + `+4 min` Church Clock mechanics, **Piece P7** Thu–Sat River & Boat Festival calendar toggle, and the **3 festival boats** physics/asset specs.

---

## 1. Master American-English Sign & Poster Registry

Every player-facing sign in Wend County uses strict **American English & American units** (`Miles`, `Feet`, `Parking Lot`, `Trucks`, `License`, `Neighborhood`). Automated check `nw_tolvermill_blocks` / `nw_outcroppings_blocks` fails if any sign string contains `lorry`, `car park`, `kilometres`, `motorway`, `licence`, `creamery`, or `dairy`.

### Existing Posters to Mount (Already in `mods/base/ads/`)
- `tolvermill_fest_tall` & `tolvermill_festival_wide` — mounted at Toll House Kiosk (`[-65, -67]`), Fairground Arch (`[-66, -66]`), West County Corners Bulletin (`[-81, -48]`), and Launch 3 (`[-44, -49]`).
- `tolvermill_flour_wide` — mounted at Mill Porch (`[-64, -67]`), General Store (`[-63, -68]`), and Mill Bridge Farmstand (`[-74, -65]`).
- `wendwater_drawn_wide` & `wendwater_wide` — mounted at Shift-Road Crossroads (`[-32, -80]`) and Works Bus Shelter (`[-63, -69]`).

### Exact Sign Copy Table
| Location (Square) | Sign / Building | Exact Verbatim Sign Text |
|---|---|---|
| `[-64, -67]` | Mill Porch Flour Shop | `TOLVERMILL FLOUR — FAMILY GROUND SINCE 1808 — INDEPENDENT` |
| `[-64, -67]` | Covered Bridge Bollards | `MILL GROUNDS — FOOT & BIKE TRAFFIC ONLY — NO MOTOR VEHICLES` |
| `[-63, -69]` | Works Bus Shelter | `WENDWATER WORKS SHUTTLE • DEPARTS 5:40 AM / 1:40 PM / 9:40 PM` |
| `[-63, -68]` | General Store & PO | `TOLVERMILL GENERAL STORE & U.S. POST OFFICE` |
| `[-62, -68]` | Early Shift Cafe | `EARLY SHIFT CAFE • COFFEE & HOT BREAKFAST • OPEN 4:30 AM – 10:30 PM` |
| `[-62, -68]` | Township Hall | `WEND COUNTY — TOLVERMILL TOWNSHIP HALL` |
| `[-61, -68]` | Rural Clinic | `WENDWATER COMMUNITY CLINIC — WALK-INS 8 AM – 5 PM` |
| `[-61, -69]` & `[-62, -67]` | Boarded-Up Houses | `MEGACORP PROPERTIES • PRIVATE PROPERTY • NO TRESPASSING` |
| `[-64, -66]` | Wharf Marine Shop | `WENDWATER MARINE & BAIT — SLIPS, TACKLE & SKIFF RENTALS` |
| `[-64, -66]` | Wharf Cider House | `MILL BANK TAP & CIDER — LOCAL ORCHARD PRESS` |
| `[-66, -66]` | Fairground Arch | `TOLVERMILL RIVER & BOAT FESTIVAL • EVERY THURSDAY–SATURDAY` |
| `[-79, -78]` | Launch 1 | `UPPER WEND PUBLIC BOAT LAUNCH • NO WAKE NEAR DOCKS` |
| `[-44, -49]` | Launch 3 & Bridge | `LOWER WEND PUBLIC BOAT LAUNCH` / `BRIDGE CLEARANCE 15 FT` |
| `[-49, -49]` | Outcropping 1 | `OMNI MART • GAS • BOAT FUEL • ICE` |
| `[-48, -49]` | Outcropping 1 | `WEND BAIT & MARINE SUPPLY` |
| `[-49, -48]` | Outcropping 1 | `TOLVERMILL 3 MI • LOWER WEND LAUNCH 0.3 MI • PORT ACCORD 4 MI` |
| `[-33, -81]` | Outcropping 2 | `OMNI MART • OPEN 24 HOURS • FLEET CHARGING` |
| `[-32, -81]` | Outcropping 2 | `COUNTY LINE AUTO & FARM SUPPLY` |
| `[-33, -80]` | Outcropping 2 | `SHIFT-LINE DINER • BREAKFAST ALL DAY` |
| `[-32, -80]` | Outcropping 2 | `WENDWATER LABORATORIES — 1.5 MI EAST — EMPLOYEES & DELIVERIES ONLY` |
| `[-81, -49]` | Outcropping 3 | `WESTSIDE HARDWARE & FEED — SEED, GRAIN & ORCHARD SUPPLIES` |
| `[-80, -49]` | Outcropping 3 | `WEST COUNTY GAS & TIRE` |
| `[-74, -65]` | Family Farmstand | `MILL BRIDGE ORCHARD — FRESH APPLES, SWEET CORN & TOLVERMILL FLOUR` |
| `[-27, -81]` | Water Intake | `WENDWATER LABORATORIES — WATER INTAKE #1 — LICENSED DRAW` |
| `[-22, -81]` | Machine-Farm Belt | `MEGACORP AGRI-SYSTEMS — AUTONOMOUS ZONE — KEEP CLEAR` |

---

## 2. Tolvermill & Wend County NPC Cast & Schedules

Surnames may playfully reflect trades (approved canon, Dec 18). Every named local carries a **Sun–Wed (ghost-town)** routine and a **Thu–Sat (festival)** routine, plus a lore hook tied to `mods/base/lore/city.md`.

| NPC Name | Role & Home Square | Sun–Wed Routine (Ghost Town) | Thu–Sat Routine (Festival) | Lore / Talk Hook |
|---|---|---|---|---|
| **Gideon Stonegrind** | 5th-gen Miller (`[-63, -68]` Miller's House) | Opens Mill Porch `09:00–15:00`, inspects headgate, walks green at dusk. | Runs live grist demonstrations at `[-64, -67]` `09:00–18:00`. | Refuses to renew Wendwater's river water lease next year; proud that Tolvermill Flour is independent. |
| **Marge Counter** | General Store & Post Office (`[-63, -68]`) | Opens `07:30–17:00`; sweeps porch; chats with mail truck. | Open late `07:00–20:00`, stocks extra ice & flour sacks. | Remembers when the store was boarded up from 1979 to 2007; knows who owns every boarded house. |
| **Ray Percolate** | Early Shift Cafe Owner (`[-62, -68]`) | Two peaks: `04:30–06:30` (morning bus) and `20:30–22:30` (night bus); dead quiet midday. | Packed patio all day `06:00–22:00`. | Jokes that the sweet fermentation smell blowing west from Wendwater drives people straight into his cafe. |
| **Nora Pillwright** | Former Wendwater Lab Tech (`[-62, -67]` Frame House) | Works part-time at Mill Bridge Farmstand (`[-74, -65]`), walks the riverbank evenings. | Volunteers at the festival info booth (`[-66, -66]`). | Wrote the 2014 memo on the withdrawn 2015 pill and lost her job; half the village backs her, half resents her. |
| **Hank Dockery** | Wharf Dockmaster & Bait Shop (`[-64, -66]`) | Repairs skiffs at `[-65, -66]` `08:00–16:00`; quiet shop. | Manages all 4 covered slips & boat rentals `07:00–21:00`. | Tracks water depth below the falls; complains whenever Wendwater draws hard in August. |
| **Tessa Shiftman** | Wendwater Night-Shift Tech (`[-62, -70]` Glebe Duplex) | Sleeps `07:00–14:30`, catches `21:40` works bus on the green (`[-63, -69]`). | Off shift Friday/Saturday; hangs out at Mill Bank Tap & Cider. | Wishes the schoolkids wouldn't yell on the green before noon while night shift is sleeping. |
| **Caleb Orchard** | Mill Bridge Orchard Farmer (`[-74, -65]`) | Tends apple/corn plots `06:00–17:00`, stocks roadside farmstand. | Runs fresh cider & apple stall at Fairground Pavilion (`[-66, -66]`). | Competes head-on with Megacorp's autonomous greenhouses 3 miles east; refuses to sell his bridge land. |

---

## 3. Works Bus Schedule & `+4 Minute` Church Clock Mechanic

- **Works Bus Route (`bus.glb`, Wendwater teal stripe)**:
  - Arrives at `[-63, -69]` (`mill_works_shelter`) at `05:35`, `13:35`, `21:35`; boards 2–4 Glebe commuters; departs strictly at **`05:40`, `13:40`, `21:40`**.
  - Drives north on `mill_town_link` → east on `row_-5_1` (passing Shift-Road Crossroads Omni Mart at `[-33, -81]`) → enters Wendwater Laboratories gate (`[-11, -81]`).
  - Reverse shift drop-offs return to Tolvermill Green at `06:25`, `14:25`, `22:25`.
- **Church Clock Offset (`[-62, -69]`, `kit_country_church_painted`)**:
  - Clock face reads `world_time_minutes + 4` permanently (lore canon: moved 4 minutes fast so shift workers don't miss the works bus). Verified by a 1-line check in `nw_tolvermill_blocks`.

---

## 4. Thu–Sat River & Boat Festival Systems Spec (Piece P7 — Phase 2)

Isolated completely from Pieces P0–P6 so map geometry ships clean first. Reads the game's existing calendar day-of-week (`core/calendar` / `sweep.json` `calendar` check).

| State | Active Window | What Changes on `[-66..-64, -66..-64]` & `[-63, -69]` |
|---|---|---|
| **Ghost Town (Default)** | **Sunday 00:00 – Wednesday 23:59** | Midway booths shuttered/tarped; `kit_carnival_wheel` & `kit_carnival_spinner` hidden/packed; bandstand empty; 2–4 ambient NPCs in town; 1 skiff + 1 runabout tied at Launch 2 slips. |
| **River & Boat Festival** | **Thursday 08:00 – Saturday 23:00** | Midway booths open + string lights on at dusk; Megacorp/Wendwater-sponsored canopy banners unfurled on `mill_festival_pavilion`; classic wooden runabouts displayed on lawn cradles (`[-65, -65]`); live acoustic/bandstand audio on Green (`[-63, -69]`) and Pavilion; **16–24 festival NPCs** (within draw/CPU budget) + 2 visiting boats moored at `[-65, -65]` piers; Passenger Ferry runs hourly scenic loop from Launch 2 (`[-65, -66]`) down to Launch 3 (`[-44, -49]`) and back. |

---

## 5. Three Festival Boats Spec (Vehicles & Physics)

All 3 spawn cleanly at **Launch 2 (`[-65, -66]` covered slips)**, fit under the `row_-3_1` bridge (`>= 4.5 m` clearance), and sync identically between host and guest (`boat` / `waterbar` / `boat_head` checks).

| Boat | Vehicle ID & Model | Length × Beam | Max Speed | Seats | Notes |
|---|---|---|---|---|---|
| **Passenger River Ferry** | `base:river_ferry` *(adapt existing `art/data/` ferry + `1-mat` painted)* | `11.5 m × 3.8 m` | `18 mph` (`8.0 m/s`) | `1 pilot + 8 passengers` | Flat deck, canopy roof (`height 3.1 m` — clears `4.5 m` bridge cleanly). Runs Thu–Sat loop or player-drivable anytime. |
| **Flat-Bottomed Aluminum Skiff** | `base:aluminum_skiff` *(new `aluminum_skiff.glb` + `mods/base/vehicles/aluminum_skiff.json`)* | `4.6 m × 1.65 m` | `24 mph` (`10.7 m/s`) | `1 pilot + 2 passengers` | Lightweight outboard tiller boat; agile on narrow Upper Wend & kettle ponds; easy to beach/re-launch. |
| **Classic Wooden Runabout** | `base:wooden_runabout` *(adapt existing `art/data/` runabout / `motorboat.glb` + `1-mat` varnished mahogany paint)* | `5.8 m × 2.1 m` | `38 mph` (`17.0 m/s`) | `1 pilot + 3 passengers` | Flagship festival showpiece; fast Lower Wend run from Tolvermill Wharf to Port Accord in ~4 minutes. |

---

## 6. Complete NW Quadrant Paper Pack Index
1. **[nw_spec.md](nw_spec.md)** — Master quadrant spec, canon, road/river geometry, `P0–P7` disjoint build order, `sweep.json` & D3D12 `nw_views.json`.
2. **[nw_tolvermill_blocks.md](nw_tolvermill_blocks.md)** — Layer 1: Exact 23-square Tolvermill layout, `1-mat` painted-sheet gate, P1.5 asset bake list.
3. **[nw_outcroppings_blocks.md](nw_outcroppings_blocks.md)** — Layer 2: Exact 12-square lot plans for all 3 major-intersection commercial outcroppings.
4. **[nw_river_and_rural.md](nw_river_and_rural.md)** — Layer 3: Exact 69-square riverfront boat-dock homesteads, 3 public boat launches, 5 family farms, machine-farm belt, and 24 inland pockets.
5. **[nw_lore_cast_festival.md](nw_lore_cast_festival.md)** — Layer 4: American-English sign copy, NPC cast/schedules, Works Bus + `+4 min` clock, Thu–Sat Festival toggle, and 3-boat specs.
