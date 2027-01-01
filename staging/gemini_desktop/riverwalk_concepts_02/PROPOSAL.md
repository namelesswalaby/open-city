# The Branches · Lower Riverwalk Commercial & Public Event Concepts (Pass 02)

Second-pass architectural proposal developing Reply 33 against the built in-game geometry (`game/`), municipal signage references (`signs/`), and ground walk survey (`survey/`). No shop construction or name approval is implied. All candidate footprints, heights, and clearances are **provisional** pending Codex's in-game collision and terrain check.

## 1. Geometry Alignment & Corrections from Reply 33

* **Two separate banks, zero added river structures:** The mid-river footbridge, canyon cliffs, waterfall weir, and multi-pier viaduct arch bays from Reply 33's atmosphere paintings are removed. Both banks use the actual built terrain, calm ~280 m (919 ft) waterway, gentle grass-and-sand shorelines, downstream `East 4 / West 4` stepped foundation gardens and high louvers (`East.jpg`, `West.jpg`), and the two 320 m (1,050 ft) clear-span river arches (`North Crossing` centered at `Z = -5210`, `South Crossing` centered at `Z = -4890`, each 60 m / 197 ft deep with 12 m / 39 ft stone abutments). The upper reservoir trail remains a separate high route upstream of the dam.
* **Protected public clearances:** The 4.0 m (13.1 ft) East Parking Passage (`Z = -5231 to -5227`, connecting to the 26 ft P1 stair and working P1/P2/Hall elevator in `Lobby.jpg`), the forked brass lantern (`X = 6585.0, Z = -5233.6`), both 4.0 m stone public walks (`RiverWalkE` and `RiverWalkW`), and all four arch springings (`Y = 9.00 m` at abutment faces) stay 100% open.
* **Activity pulled off the through walks:** Every storefront sits on a recessed landward plinth behind a dedicated 2.2 to 2.8 m (7.2 to 9.2 ft) stone queue, bike-docking, or patio apron so walkers pass every queue without stepping off the 4.0 m public path.
* **Signage separation:** Forest green `#254a43`, ivory `#ffebbd`, brass `#bd944c`, and the forked-branch emblem (`signs/header_riverwalk.svg`, `public_blade_l.svg`, `river.svg`) remain reserved strictly for municipal portals, lift cairns, and directional blades. Independent businesses use distinct single-story silhouettes, warm natural materials, and drawn Open Sans lettering with zero block, pixel, or stencil type and zero real-world brands.

## 2. Provisional Tenant Summary Table

| Bay & Station (Game m) | Proposal | Bank | Provisional Footprint (Frontage × Depth) | Reusable `art/` Kits | New System Needed? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bay E-N1** (`Z -5220..-5208`, `X ~6596`) | **Bait & Bikes** | East | 9.5 × 5.0 m (31 × 16.5 ft) + 2.6 m dock pad | `kit_branches_bike_rack_rental`, `kit_branches_lockers` | **Flag:** Only if timed rental deposit or rod casting is added |
| **Bay E-N2** (`Z -5205..-5193`, `X ~6599`) | **Archway Cafe** | East | 8.5 × 5.2 m (28 × 17 ft) + 4.0 × 5.2 m side patio | `kit_branches_cafe_counter`, `branches_cafe.py` props | **Flag:** Only if seated NPC table service is added |
| **Bay E-N3** (`Z -5190..-5176`, `X ~6602`) | **Keep Bay Open** | East | Unbuilt turf & exposed stone arch springing | Existing turf & abutment mesh | None (recommended empty bay) |
| **Bay E-M1** (`Z -5062..-5050`, `X ~6624`) | **Swim & Beach** | East | 8.0 × 4.5 m (26 × 15 ft) + 2.8 m rinse deck | `kit_branches_gift_shelves`, 4-door locker module | **Flag:** Player swimwear swap or floating river tubes |
| **Bay E-S1** (`Z -4940..-4924`, `X ~6645`) | **Damhead Grill** | East | 11.0 × 6.0 m (36 × 19.7 ft) + 8.0 × 6.0 m patio | Gully's hood, grill, fryers, taps & pass kit | **None** (uses existing counter food purchase) |
| **South Arch** (`Z -4908..-4872`, `X ~6654`) | **Event Commons** | East | 36.0 × 14.0 m (118 × 46 ft) landward plaza | Stone slab, brass trim, low wash lamps | **Flag:** Scheduled crowd/band spawn toggle if dynamic |
| **Bay W-N1** (`Z -5206..-5196`, `X ~6296`) | **River Ice** *(First Build)* | West | 5.5 × 3.8 m (18 × 12.5 ft) + 5.5 × 3.6 m porch | Counter base from `kit_branches_cafe_counter`, benches | **None** (single walk-up counter item buy) |

## 3. Storefront Proposals (Detailed Breakdown)

### 1. Bait & Bikes (`Bay E-N1`, East Bank North Crossing Undercroft)
* **Bank & Station:** East Bank (`Z = -5220 to -5208`, `Y ~3.86–4.07 m`), set 9 m (30 ft) south of the P1 passage throat so the arrival court and forked lantern remain unobstructed.
* **Public Use:** Trail e-bike dock, daypack and wet-gear PIN lockers, live bait cooler, and river/reservoir tackle counter for visitors arriving from P1 public parking.
* **What the Player Can Do:** Undock and ride a green step-through electric trail bike, open any of the 13 hinged PIN locker doors (`Door_1..Door_13`), or buy bait and trail snacks at the Dutch window.
* **Visual Identity:** Single-pitch sloped dark-slate shed roof (3.1 m / 10.2 ft high, leaving >6 m clear below the arch soffit) over weathered cedar siding (`#9c6f44`), open timber porch framing six docked e-bikes on the left and oak lockers on the right, and a reed-sage fascia board (`#465e49`) with cream Open Sans Bold `BAIT & BIKES` lettering.
* **Provisional Size & Service Access:** 9.5 m frontage × 5.0 m depth (31 × 16.5 ft) behind a 2.6 m (8.5 ft) off-walk docking apron. Restocked by electric hand-cart down the P1 hollow path and 4.0 m passage during early off-hours (`06:00–08:30`).
* **Opening / Closing Detail:** Sliding barn-track vertical cedar slat screen locks across the tackle counter at `20:00`, while the front e-bike charging rail and 13-door PIN locker bank remain lit and usable `24/7`.
* **Reuse & System Flag:** Directly reuses `kit_branches_bike_rack_rental`, `kit_branches_lockers`, and folded map stacks from `kit_branches_gift_shelves`. **New system flag:** Free bike mount + static counter item buy needs zero new code; timed hourly deposit/return or active fishing-rod casting requires a new gameplay system.

### 2. Archway Cafe (`Bay E-N2`, East Bank North Crossing South-Center)
* **Bank & Station:** East Bank (`Z = -5205 to -5193`, `Y ~3.86–4.35 m`), separated from Bait & Bikes by a 3.0 m planted gap where afternoon sun reaches under the south rim of the North Crossing arch.
* **Public Use:** Morning espresso, pastries, cider donuts, and evening flatbreads with four small two-top bistro tables set on a sunken landward side court off the walk.
* **What the Player Can Do:** Enter through wide double glass doors (preserving Gully's-benchmark interior glass sightlines) or order at the side pass-through window to buy coffee and bakery consumables.
* **Visual Identity:** Flat-roofed charcoal-mullion glazed conservatory (3.25 m / 10.7 ft high) with a cantilevered brushed-copper cornice (`#9e583c`), warm white-oak knee panels (`#856242`), and mixed-case ivory Open Sans `Archway Cafe` lettering on a deep terracotta-bronze signboard (`#6e3b28`).
* **Provisional Size & Service Access:** 8.5 m frontage × 5.2 m depth (28 × 17 ft), plus a 4.0 × 5.2 m (13 × 17 ft) side bistro court set 2.2 m landward of the East Walk curb. Restocked via morning P1 hand-cart (`06:00–08:00`, 24 m south of passage).
* **Opening / Closing Detail:** Bi-fold glass doors fold wide against brass stops (`06:30–21:00`); after hours, doors latch flush, patio chairs stack inside, and a single warm amber pendant stays lit over the terrazzo espresso bar.
* **Reuse & System Flag:** Reuses `kit_branches_cafe_counter` (terrazzo top, pastry case, dual-group espresso machine, stacked mugs) and pendant/cup details from `branches_cafe.py`. **New system flag:** Standard counter consumable buy works today; seated NPC table service or carried coffee cups require a new system.

### 3. Swim & Beach (`Bay E-M1`, East Bank Mid-Bank Swimmer Shoreline)
* **Bank & Station:** East Bank (`Z = -5062 to -5050`, survey samples `92–96`), positioned opposite the natural `Y = 1.60 m` (5.2 ft) low sandy-grass swimmer shoreline midway between the two crossings.
* **Public Use:** River towels, sun hats, sandals, goggles, four wet-bag lockers, and a free exterior freshwater foot-rinse tap on a slatted timber deck.
* **What the Player Can Do:** Browse open display alcoves, use the exterior rinse post, or trigger an optional summer athletic/swimwear outfit swap.
* **Visual Identity:** Breezy whitewashed-ash open cabana (3.0 m / 9.8 ft high) with a lake-blue (`#2d5f7c`) and warm-sand (`#efe4c8`) striped canvas awning, recessed colorful folded-towel cubbies, and deep-navy Open Sans `SWIM & BEACH` lettering on a sand signboard. Zero bulky inflatables encroaching on the walk.
* **Provisional Size & Service Access:** 8.0 m frontage × 4.5 m depth (26 × 15 ft) behind a 2.8 m (9.2 ft) off-walk slatted rinse-and-browse deck. Light dry-goods cart restock from P1 before `08:30` (zero grease or heavy beverage kegs).
* **Opening / Closing Detail:** Open fair-weather days (`09:00–19:00`); in rain or after closing, the canvas valence retracts and perforated aluminum roll-down grilles drop behind the front posts while the side foot-rinse tap stays active.
* **Reuse & System Flag:** Reuses `kit_branches_gift_shelves` (re-colored folded towel blocks and hats), a 4-door slice of `kit_branches_lockers`, and `branches_sport.py` athletic palettes. **New system flag:** Live player clothing purchase/changing booth or water-float physics require new systems.

### 4. Damhead Grill (`Bay E-S1`, East Bank North of South Crossing)
* **Bank & Station:** East Bank (`Z = -4940 to -4924`, `Y ~3.15–3.30 m`), immediately north of the South Crossing arch shadow so its kitchen flue vents cleanly to open sky without sooting the stone arch soffit, while framing the north edge of the South Arch Event Commons.
* **Public Use:** Counter-service fried lake perch baskets, burgers, grilled corn, and cold root beer or lemonade with a walled landward umbrella terrace overlooking the river and event plaza.
* **What the Player Can Do:** Buy hot meal consumables at dual walk-up order/pickup windows (viewing the stainless hood and flat-top grill silhouette inside) and sit at six shaded four-top umbrella tables off the walk.
* **Visual Identity:** Horizontal coursed-limestone and red-cedar grillhouse (3.4 m eaves + 0.75 m lit clerestory monitor and matte-steel flue = 4.15 m / 13.6 ft distinct silhouette), rust-red standing-seam window hood (`#8b3a2b`), and dark-charcoal Open Sans `DAMHEAD GRILL` lettering on warm cream stone (`#f6ead4`).
* **Provisional Size & Service Access:** 11.0 m frontage × 6.0 m depth (36 × 19.7 ft) plus an 8.0 × 6.0 m (26 × 19.7 ft) recessed umbrella patio, behind a 2.6 m off-walk queue pad. Serviced by electric utility cart from the rear `East 4` core through-gap (`Z ~-4855`, see **Owner Question Q2**) so grease and bulk food never travel 300 m down the pedestrian walk.
* **Opening / Closing Detail:** Dual insulated steel window shutters hinge upward as secondary rain/sun hoods (`11:00–22:00`, `23:00` on event evenings) and lock flush at closing; patio umbrellas collapse into brass deck sleeves.
* **Reuse & System Flag:** Reuses the Gully's fast-food back-line kitchen kit (hood, flat-top grill, fryers, unbranded drink fountain, order pass) and `branches_w1` ashlar stone materials. **Zero new game systems needed.**

### 5. River Ice (`Bay W-N1`, West Bank North Crossing Shelter — Recommended First Build)
* **Bank & Station:** West Bank (`Z = -5206 to -5196`, `Y ~3.50–3.95 m`), tucked under the southern shelter of the North Crossing west arch right where the brass-inlaid West Turn Deck (`branches_west_turn.csv`) meets the south walk. Reached independently via the West 1 stair/lift stack and West shore walk.
* **Public Use:** Quiet walk-up lake custard, shaved ice, lemonade, and rainy-day hot spiced cider window paired with a deep `24/7` dry rain porch sheltering three fixed cedar benches.
* **What the Player Can Do:** Step off the wet or sunny 4.0 m West Walk under the cantilevered zinc canopy to buy a dessert or hot drink consumable and watch East Bank lights across the water.
* **Visual Identity:** Compact chamfered butter-cream tile (`#efe3c2`) and slate-teal (`#3c6b73`) lantern kiosk (3.05 m / 10.0 ft high) topped by a broad 2.4 m cantilevered standing-seam zinc-and-timber canopy spanning both the window apron and bench porch, with a softly backlit milk-glass transom reading `RIVER ICE` in slate Open Sans.
* **Provisional Size & Service Access:** 5.5 m kiosk frontage × 3.8 m depth (18 × 12.5 ft) plus a 5.5 × 3.6 m (18 × 11.8 ft) covered bench porch, set 2.4 m landward of the West Walk curb. Hand-cart restock (pre-mixed cartons, zero fryer/hood) directly from the `8 × 12 m` West Shared Stair/Lift stack less than 30 m (98 ft) away.
* **Opening / Closing Detail:** Counter-balanced folding timber-and-brass shutter drops flush over the serving window (`21:30` or heavy storms), while the warm soffit strip and three covered cedar benches stay open `24/7` as a dry public rain shelter.
* **Reuse & System Flag:** Adapts terrazzo counter base from `kit_branches_cafe_counter` and timber/brass trims from `branches_paths.py` as a sealed window-service shell. **Zero new game systems needed.**

## 4. Build Priority & Empty-Bay Recommendations

* **Recommended Small First Build — `River Ice` (`Bay W-N1`):** At 5.5 × 3.8 m (`< 1,500 tris`), `River Ice` needs no enterable room collision, no kitchen hood or grease routing, and zero new gameplay code, while giving the quieter West Bank a genuine year-round stop and rain shelter (`05_view_west_bank_rain.png`). It validates off-walk queue geometry, drawn Open Sans fascia lighting, and hinged closed-shutter states in a single small asset pass. *(If testing the East Bank P1 arrival side first is preferred instead, `Bait & Bikes` is the fastest East build because `kit_branches_bike_rack_rental` and `kit_branches_lockers` already exist as finished GLBs.)*
* **Recommended Bay to Keep Empty — `Bay E-N3` (`East Bank, Z = -5190 to -5176`):** In `survey/branches_walk_heights.csv`, `sample 48` (`Z = -5185.0`) climbs to a **`Y = 5.20 m` (17.1 ft) walk crest** (`east_m = 5.16 m`) directly under the North Crossing's southern `Y = 9.00 m` arch springing, leaving only `~3.80 m` (12.5 ft) of raw vertical clearance before slab/roof thickness and dropping 1.68 m (5.5 ft) over the next 45 m south. Leaving `Bay E-N3` permanently open avoids deep retaining cuts, keeps the raw stone arch springing exposed to grass, breaks up any strip-mall row, and opens a clean diagonal river sightline from P1.

## 5. Free Public Event Operations (`South Arch Commons`, `Z = -4908 to -4872`)

Positioned under the 60 m deep single-span South Crossing on the East Bank (`samples 147–159`, gentle grade `Y = 2.62–3.24 m`, clear headroom `~5.8–12.7 m`), the **36 × 14 m (118 × 46 ft) Event Commons** sits strictly landward of the 4.0 m East Walk, leaving 12 m (39 ft) open buffers at both the north and south arch springings.

* **Clear passage independent of buying anything:** A flush brass stud line along the walk's landward curb (`x_loc = +144.2`) plus a 1.8 m (6.0 ft) browse setback keeps all pop-up `3 × 3 m` market tents, portable `6 × 4 m` bandstand risers, and audience queues off the **full 4.0 m (13.1 ft) waterside public walk**. Joggers, residents, and swimmers pass freely along the river edge during peak dusk crowds without tickets, detours, or purchases (`04_view_event_space_dusk_in_use.png`).
* **Barrier-free route:** Visitors travel step-free from P1 blue accessible stalls (`branches_parking.py` Row 5) through the working P1 elevator (`Lobby.jpg`) to the `10.5 m` lower landing, down the `<= 1:12` rested hollow ramp and 4.0 m East Passage (`Z = -5230`), and south along the 4.0 m East Walk onto the flush (`0 mm` lip) stone plaza. A **1.8 m wide `1:20` sloped limestone ramp** wraps the north end of the three seating tiers up to a level `+0.90 m` wheelchair and stroller companion viewing bay.
* **Off-walk loading & teardown:** Electric market carts and compact band gear load via a **6.0 × 4.5 m (19.7 × 14.8 ft) flush stone loading pad** tucked behind collapsible bollards at the south-east landward corner (`Z = -4872..-4866`) during pre- and post-event windows (`15:30–16:30` and `21:30–22:15`), routed off the `East 4` core gap (`Owner Q2`) so vehicles never cross the waterside walk.
* **Ordinary-day state when the market or band goes home (`03_view_event_space_ordinary_day.png`):** Tents, portable timber stage decks, and freestanding festoon poles lift out and their flush brass deck sleeves cap flat (`0 mm` trip hazard). No dead fencing or bare scaffolding remains: the **three wide low limestone tiers (`3 × 0.30 m` rise × `1.20 m` tread)** and **two fixed stone chess/picnic tables** operate every day as calm, free public river-watching ledges and sunny lunch steps.

## 6. Questions for the Owner (Structural & Terrain Confirmations)

1. **Q1 — Abutment Shore Power & Water Bollard:** May we place one recessed brass utility bollard (`200A` event power + potable water tap, zero cutting into structural arch ribs) at the toe of the South Crossing east abutment (`Z ~-4874`) to eliminate generator noise, or should events run strictly on battery packs?
2. **Q2 — East 4 Core Gap Service Spur:** `branches_masonry.py` preserves a `> 6 m` ground through-route between the `East 4` outer foundation cores and outer wall (`Z ~-4855`). May small electric service carts use a compacted stone spur from that gap to supply `Damhead Grill` and `South Arch Commons`, keeping heavy deliveries off the 300 m pedestrian walk from P1?
3. **Q3 — Landward Plinth Leveling Behind the Walk:** `survey/branches_walk_heights.csv` records the 4.0 m walk ribbon (`west_m`, `centre_m`, `east_m`), not landward bank slope 3 to 16 m behind the curb. Are low stepped stone leveling plinths (`0.15–0.60 m` turf retaining skirts) acceptable behind the existing walk curb while leaving the walk mesh and skyline untouched?
4. **Q4 — Undercroft Evening Lighting Mounting:** Should evening plaza and storefront lighting mount exclusively on pavilion eaves and freestanding brass poles (zero fixtures attached to `RiverArch` masonry), or is recessed warm graze lighting along the abutment base slab permitted?

## 7. Package Contents (`riverwalk_concepts_02.zip`)

* `PROPOSAL.md` — This second-pass design, tenant, reuse, and free public event proposal.
* `01_two_bank_plan.png` — Survey-traced two-bank master plan (`North = -Z` up, game meters) plus enlarged North Crossing and dual-state South Arch Event Commons operational plans.
* `02_view_east_passage_summer.png` — View 1: Walker emerging from the clear East Parking Passage past the forked lantern toward `Bait & Bikes` and `Archway Cafe` on a summer afternoon.
* `03_view_event_space_ordinary_day.png` — View 2: `South Arch Event Commons` and `Damhead Grill` on an ordinary sunny afternoon with open limestone sitting ledges and clear 4.0 m public walk.
* `04_view_event_space_dusk_in_use.png` — View 3: Matching camera at dusk showing a free acoustic band and pop-up market stalls in use while evening walkers pass freely along the unbroken 4.0 m riverwalk.
* `05_view_west_bank_rain.png` — View 4: Quieter West Bank in rain showing `River Ice` and its `24/7` dry cantilevered cedar-bench rain porch set off the brass-inlaid West Walk.
* `06_storefront_sheet.png` — Scaled storefront elevations, silhouettes, Open Sans signage vs. `#254a43` / `#ffebbd` / `#bd944c` municipal standard, cross-section, and after-hours shutter details.
