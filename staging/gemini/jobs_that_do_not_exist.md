# Audit: Talk Lines Naming Jobs or Places Not in the Data

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 19.*

## Chosen
- **Scope checked**: Audited every file in `mods/base/talk/` (`talk.json`, `barks.json`, `city_life.json`, `regional_talk.json`, `oxgate_and_commuters.json`; `README.md` has documentation only) against `mods/base/people/jobs.json`, `mods/base/npcs/*.json`, `mods/base/maps/city.json` (49 unique placed blocks), `mods/base/maps/region.json` (168 unique placed blocks), and `mods/base/blocks/*.tscn`.
- **Recommendation rule**: Where the physical building or town already exists on `region.json` (e.g., Oxgate's `oxgate_sale_yard`, `oxgate_paddock`, `oxgate_steves`, and `omni_mart_quarry_road`), recommend **add the job** (or add the block to `jobs.json`'s `at` list). Where the line names a building, train route, or service that does not exist on the map (e.g., Oxgate's inn parlour, a night train to MRMC, or `base:medic`), say plainly whether to **change the line** or **add the missing NPC/job** when its block lands.

## Summary of files in `mods/base/talk/`
- `mods/base/talk/barks.json`: **Clean** (no job filters or unplaced place names; only `gun_seen` waits for its reaction hook).
- `mods/base/talk/talk.json`: **2 dead lines** (`base:medic` has no `mods/base/npcs/medic.json`).
- `mods/base/talk/city_life.json`: **3 dead lines** (`base:medic`), **1 wrong place in text** (`exp_megastaff_4` puts a night train on the robot works instead of Wendwater), and **3 lines whose `jobs.json` jobs only have blocks on `city.json`, not `region.json`** (`Water engineer`, `Baggage handler` / `Aircraft fitter`, `Forester`).
- `mods/base/talk/regional_talk.json`: **4 lines whose `jobs.json` blocks are missing from the place the line talks about on `region.json`** (`Farmhand` has no Oxgate block in `jobs.json`; `Pump attendant` / `Mechanic` lack `base:omni_mart_quarry_road`).
- `mods/base/talk/oxgate_and_commuters.json`: **23 dead lines across 10 Oxgate jobs missing from `jobs.json`**, plus **1 `Farmhand` line** missing Oxgate from `jobs.json` on `region.json`.

---

## 1. Jobs in `talk/` that do not exist in `mods/base/people/jobs.json`

All 23 Oxgate lines in `mods/base/talk/oxgate_and_commuters.json` filter on the ten settler trade names from `mods/base/districts/farm_town.json`, none of which exist in `mods/base/people/jobs.json`:

| File | Line ID | Missing job(s) | Line text | Recommendation |
|---|---|---|---|---|
| `mods/base/talk/oxgate_and_commuters.json` | `ox_grazier_1` | `Grazier` | `"Pasture's holding on the west rise, long as the drainage ditch doesn't choke after a storm."` | **Add the job**: `"Grazier"` at `["base:oxgate_paddock"]`, `hours: [5, 15]`, `only_near: true` (block is already on `region.json`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_grazier_2` | `Grazier` | `"Up before the mist clears off the paddocks. Beasts don't care what day of the week it is."` | **Add the job** (`Grazier`, as above). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_grazier_rain` | `Grazier`, `Drover` | `"Oilskin's soaked clean through at the shoulders, and the gateway mud's ankle-deep."` | **Add both jobs** (`Grazier` at `base:oxgate_paddock`; `Drover` at `base:oxgate_sale_yard`, `base:oxgate_paddock`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_drover_1` | `Drover` | `"Street's thirty metres front to front by the old charter so you can turn a herd without scraping a parlour window."` | **Add the job** (`Drover` at `["base:oxgate_sale_yard", "base:oxgate_paddock"]`, `hours: [6, 16]`, `only_near: true`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_drover_short` | `Drover` | `"City drivers lean on the horn round Yard End like fifty head of cattle are going to vanish into thin air."` | **Add the job** (`Drover`, as above; Yard End is `base:oxgate_sale_yard`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_dealer_1` | `Cattle dealer` | `"Never nod twice in the sale ring unless you brought a lorry big enough to take them home."` | **Add the job**: `"Cattle dealer"` at `["base:oxgate_sale_yard"]`, `hours: [7, 16]`, `only_near: true` (sale ring exists in `oxgate_sale_yard.tscn`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_dealer_2` | `Cattle dealer` | `"Good weight on the hill stock this month. Even Port Accord butchers are paying cash at the gate."` | **Add the job** (`Cattle dealer`, as above). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_dealer_crime` | `Cattle dealer`, `Auctioneer` | `"Pull a stunt like that in Oxgate and every yard from here to Drove Road knows your face before sundown."` | **Add both jobs** (`Cattle dealer` and `Auctioneer` at `["base:oxgate_sale_yard"]`, `only_near: true`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_auctioneer_1` | `Auctioneer` | `"Voice goes hoarse by two o'clock on a sale day. Tea with honey's the only thing keeps the gavel moving."` | **Add the job**: `"Auctioneer"` at `["base:oxgate_sale_yard"]`, `hours: [8, 17]`, `only_near: true`. |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_auctioneer_2` | `Auctioneer` | `"Pens are washed down, tallies squared, and nobody argued the weighbridge today. Call that a miracle."` | **Add the job** (`Auctioneer`, as above). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_innkeeper_1` | `Innkeeper` | `"Two hundred years drovers have drunk on this street. Boards creak, slate holds, beer's cold."` | **Change the line (or hold)**: Oxgate has **no inn/pub block** on `region.json` (`oxgate_row_a/b/c` are houses and cart sheds only). Either change `job` to `["Bar staff"]` (rewriting "this street" for `stanehollow_pub`) or hold `"Innkeeper"` until an Oxgate inn block is built. |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_innkeeper_night` | `Innkeeper` | `"Settle your tab in cash if you're staying—half the card lines out from Port Accord drop when the wind gets up."` | **Change the line (or hold)** until an Oxgate inn exists (as above). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_innkeeper_short` | `Innkeeper` | `"Start a brawl in my parlour and you're walking back to the motorway."` | **Change the line (or hold)** until an Oxgate inn exists (as above). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_saddler_1` | `Saddler` | `"Less harness leather these days, more lorry straps, gaiters, and tractor seats. Stitching's the same."` | **Change the line (or add yard job)**: No saddlery shop exists in Oxgate's blocks. Either add `"Saddler"` (`share: 1`, `at: ["base:oxgate_sale_yard"]`, working out of a yard shed) or fold into `oxgate_row_a` once a shopfront lands. |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_saddler_2` | `Saddler` | `"Smell of wax and hide never leaves your coat. Beats petrol fumes inside the city ring."` | **Add yard job** (`Saddler` at `base:oxgate_sale_yard`, `only_near: true`) or hold for an Oxgate shop block. |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_coop_1` | `Co-op storeman` | `"Fencing wire, salt blocks, and winter feed—if Steve's doesn't stock it on the corner, the co-op shed has a pallet of it."` | **Add the job**: `"Co-op storeman"` at `["base:oxgate_sale_yard"]`, `hours: [7, 17]`, `only_near: true` (`CoopShed1`, `CoopShed2`, and `oxgate_steves` all exist on `region.json`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_coop_2` | `Co-op storeman`, `Silo hand` | `"Co-op silo's stood at Yard End since nineteen twenty-four. Built thicker than half the towers in Port Accord."` | **Add both jobs** at `["base:oxgate_sale_yard"]` (`oxgate_silo.glb` is already built and placed in `oxgate_sale_yard.tscn`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_silo_1` | `Silo hand` | `"Grain dust coats your eyelashes before seven. Good honest work, just don't strike a match near the auger."` | **Add the job**: `"Silo hand"` at `["base:oxgate_sale_yard"]`, `hours: [5, 14]`, `only_near: true`. |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_silo_fog` | `Silo hand`, `Haulier` | `"Can't even see the top of the silo in this murk. Watch the yard gate for reversing trailers."` | **Add both jobs** (`Silo hand` at `base:oxgate_sale_yard`; `Haulier` at `["base:oxgate_sale_yard", "base:depot"]`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_vet_1` | `Vet` | `"Calving at four in the morning, stitched a sheepdog at noon. At least my patients don't complain about the weather."` | **Add the job**: `"Vet"` at `["base:oxgate_sale_yard", "base:oxgate_paddock"]`, `share: 1`, `hours: [7, 18]`, `only_near: true` (country large-animal vet working the yard and paddocks). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_vet_2` | `Vet` | `"If it walks on two legs, find a hospital in Port Accord. I only carry drench and horse splints."` | **Add the job** (`Vet`, as above). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_haulier_1` | `Haulier` | `"Stock float down to the west docks at dawn, fertiliser pallets back before dark. Steering box earns its grease."` | **Add the job**: `"Haulier"` at `["base:oxgate_sale_yard", "base:depot"]`, `hours: [5, 15]`, `only_near: true` (or change `job` to `["Lorry driver"]` and add `base:oxgate_sale_yard` to `Lorry driver`). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_haulier_crash` | `Haulier` | `"Saw that smash—city drivers treat country bends like rails and wonder why they end up in a dry-stone wall."` | **Add the job** (`Haulier`, as above). |

*(Note: `mods/base/people/homes.json` also lacks `base:oxgate_row_a`, `base:oxgate_row_b`, and `base:oxgate_row_c`; adding `only_near: true` Oxgate jobs requires Oxgate homes in `homes.json` too so residents live near the yard.)*

---

## 2. NPC role in `talk/` with no NPC file in `mods/base/npcs/`

`talk.json` declares `"base:medic": { "role": "medic", "name": "{first} {last}", "job": "Paramedic" }`, but **`mods/base/npcs/medic.json` does not exist** (no paramedic NPC spawns yet):

| File | Line ID | Missing NPC / role | Line text | Recommendation |
|---|---|---|---|---|
| `mods/base/talk/talk.json` | `medic_1` | `base:medic` (`role: "medic"`) | `"If you're not bleeding, I'm not working. Have a good one."` | **Keep line and add `mods/base/npcs/medic.json`** when the ambulance role lands (standing list item). |
| `mods/base/talk/talk.json` | `medic_2` | `base:medic` (`role: "medic"`) | `"Busy day. People drive like the road owes them money."` | **Keep line and add `base:medic`** (as above). |
| `mods/base/talk/city_life.json` | `exp_medic_fire` | `base:medic` (`role: "medic"`) | `"Smoke inhalation and flash burns—every time somebody treats the ring road like a circuit."` | **Keep line and add `base:medic`** (as above). |
| `mods/base/talk/city_life.json` | `exp_medic_crime` | `base:medic` (`role: "medic"`) | `"Police count shell casings; we count pulses. Guess who runs out of tape first."` | **Keep line and add `base:medic`** (as above). |
| `mods/base/talk/city_life.json` | `exp_medic_night` | `base:medic` (`role: "medic"`) | `"Pubs empty out at midnight and A and E fills up by half past. Clockwork."` | **Keep line and add `base:medic`** (as above). |

---

## 3. Lines naming a place that does not exist (or whose job has no block on `region.json`)

| File | Line ID | Job / role | Place / mismatch | Line text | Recommendation |
|---|---|---|---|---|---|
| `mods/base/talk/city_life.json` | `exp_megastaff_4` | `role: "megacorp"` | **"night train out to the robot works"**: `region.json` has `megacorp_wendwater` (rail north to `wendwater_station`), **no rail line to MRMC** (the robot works west of the ring is served by motorway junction). | `"Half the night train out to the robot works is just engineers sleeping upright."` | **Change the line**: replace `"the robot works"` with `"Wendwater"` or `"the pharma works"` so it matches `megacorp_wendwater` and `exp_megastaff_3`. |
| `mods/base/talk/regional_talk.json` | `reg_oxgate_farm_1` | `Farmhand` | `Farmhand` is `at: ["base:farm", "base:field"]` (`city.json` only—**zero placed blocks on `region.json`**), yet the line speaks from Oxgate (`base:oxgate_steves`). | `"Half the price at Steve's Food n Stuff than driving into Port Accord, and nobody scans your plate at the turnoff."` | **Add Oxgate blocks to `Farmhand`** (`base:oxgate_paddock`, `base:oxgate_sale_yard`) in `jobs.json` so `Farmhand` spawns in Oxgate on `region.json`. |
| `mods/base/talk/regional_talk.json` | `reg_oxgate_farm_2` | `Farmhand` | Same (`Farmhand` has no `region.json` block). | `"Quiet morning in Oxgate till the stock lorries roll past the sale yard."` | **Add Oxgate blocks to `Farmhand`** (as above). |
| `mods/base/talk/regional_talk.json` | `reg_oxgate_nogrid` | `Farmhand` | Same (`Farmhand` has no `region.json` block). | `"No city relays out here. People settle their own grudges or remember your face next time you come down the road."` | **Add Oxgate blocks to `Farmhand`** (as above). |
| `mods/base/talk/oxgate_and_commuters.json` | `ox_farmhand_early` | `Farmhand` | Same (`Farmhand` has no `region.json` block). | `"Dew's still heavy on the headland grass. Best get the trailer loaded before the road warms up."` | **Add Oxgate blocks to `Farmhand`** (as above). |
| `mods/base/talk/regional_talk.json` | `reg_pump_road` | `Pump attendant`, `Mechanic` | Both jobs point only to `base:filling_station` (inside the city), **not `base:omni_mart_quarry_road`** (the Quarry Road station on `region.json`), so city attendants talk about `"the Quarry Road climb"` and `"the old pit track"` while Omni Mart Quarry Road has no assigned staff. | `"Last cheap fuel before the Quarry Road climb. Check your tyres if you're heading down the old pit track."` | **Add `"base:omni_mart_quarry_road"` to `Pump attendant` and `Mechanic`** in `jobs.json` (or split an `only_near: true` Quarry Road pump attendant job so city attendants don't say it). |
| `mods/base/talk/city_life.json` | `exp_water_eng_1` | `Water engineer` | `Water engineer` points to `["base:reservoir_dam", "base:reservoir_tower"]`, which exist **only on `city.json`**, not `region.json` (where Damhead's dam is earthwork `damhead_outlet` beside `base:damhead_upper` / `base:damhead_promenade`). | `"Thirty metres of head behind that reservoir dam up north-east. Folks turn a tap and never think twice."` | **Add a `region.json` block** (`base:damhead_upper` or place `base:reservoir_dam` at `damhead_outlet`) to `Water engineer` in `jobs.json`. |
| `mods/base/talk/city_life.json` | `exp_airport_1` | `Baggage handler`, `Aircraft fitter` | `base:apron`, `base:air_terminal`, and `base:hangars` exist **only on `city.json`**, not `region.json`. | `"Ears still ringing off the apron. Nothing quiet ever taxies out of that hangar."` | **Keep line** (active on `city.json`); dead on `region.json` until the airport blocks are placed on the region map. |
| `mods/base/talk/city_life.json` | `exp_forester_1` | `Forester` | `base:forestry` and `base:woods` exist **only on `city.json`**, not `region.json` (which uses `tree_stands` instead of `base:woods` blocks). | `"Up above forty metres it's all pine and moorstone. Half an hour out of the ring and you can hear yourself think."` | **Keep line** (active on `city.json`); add a forestry block on `region.json` (or tie `Forester` to an outer hill block) when the upland woods are built. |
| `mods/base/talk/city_life.json` | `exp_megamart_park_1` | `Mega Mart car park attendant` | Names `"the motorway cutting"`; `base:mega_mart` stands beside the Spine motorway on `region.json` (real on `region.json`, unplaced on `city.json`). | `"Four hundred trolleys and somehow six of them end up in the motorway cutting every weekend."` | **Keep line** (already valid on `region.json`). |
| `mods/base/talk/city_life.json` | `exp_out_of_work_2` | `Out of work` | Names `"the robot works gate out west"` (`base:mrmc_j2` exists on `region.json`, though MRMC has no `jobs.json` rows yet—matching `brands/megacorp.json`). | `"Tried the robot works gate out west. Security droid told me applications are online only."` | **Keep line** (the gate exists on `region.json`, and the line is literally about not getting hired there). |

Next: `staging/gemini/design_downtime.md`.
