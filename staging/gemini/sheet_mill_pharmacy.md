# Building Sheet: `mill_pharmacy`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 12.*

## Chosen
- **Block & trade keys**: `mill_pharmacy` stands in `mods/base/blocks/mill_falls.tscn` as building `"id": "pharmacy"` (`pos [66, 0.0, -104]`, `yaw: 90`, facing Main Street at the north end of Tolvermill beside `laundromat`, with `PharmacyWalk` and `PharmacyService`). Used `base:mill_falls` as the `at` key with `only_near: true`. Added a trade `"pharmacy": { "open": [8, 20], "sign": "#d8f0e4" }` in `mods/base/hours/shops.json` so Wendwater day-shift workers coming off the afternoon coach and older villagers alike can pick up prescriptions without driving into the AC.
- **Jobs**: Split into `"Village pharmacist"` (`[8, 18]`, `share: 1`, `only_near: true`, covering morning dispensing, consultations in the nook, and stock-room checks) and `"Dispensary assistant"` (`[10, 20]`, `share: 1`, `only_near: true`, handling the front till, OTC shelves, and late prescription pickups until `20:00`).
- **Unbaked waiting bench**: `art/mill_pharmacy.py` leaves `WAITING_SEAT_POS = (3.40, 0.00, 1.95)` facing `-X` completely unbaked (`1.70 × 0.88 × 0.59 m` clear bay under the east window) for Open City's interactive bench; all counters, shelves, and the consultation chair are baked into `mill_pharmacy.glb`.

## Why it is here
Converted in the late 2010s from an older single-storey clapboard draper's shop—keeping the traditional west timber display window while cutting a level-threshold accessible aluminum door into the east front bay—because Tolvermill's older residents and Wendwater shift workers had a twenty-minute bus ride just to collect repeat prescriptions. Independently owned and leased privately (not a Megacorp chemist, despite half the blister packs on the back shelf being boxed five kilometres east at Wendwater Laboratories), it pays its way on village prescriptions, work-shift aches and bandages, and quiet ten-minute check-ins inside the consultation nook.

## Who works here
Rows for `mods/base/people/jobs.json` (paired with `"base:mill_falls": { "pharmacy": "pharmacy" }` in `mods/base/hours/shops.json`, trade `"pharmacy": { "open": [8, 20], "sign": "#d8f0e4" }`):

```json
{ "name": "Village pharmacist", "at": ["base:mill_falls"], "share": 1, "hours": [8, 18], "only_near": true },
{ "name": "Dispensary assistant", "at": ["base:mill_falls"], "share": 1, "hours": [10, 20], "only_near": true }
```

## Who lives here
Nobody. `mill_pharmacy` is a single-storey `8.0 × 8.0 m` shop (`GF = 3.00 m`, closed attic under the front gable to `4.53 m`) with no living quarters (`homes.json`: omitted / `0`).

## Three things a player can use

1. **East-Wall Waiting Bench** (`props/bench`, `like: "bench"`)
   - Record: `made_of: "wood"`, `mass: 40.0`, `box: [1.70, 0.88, 0.59]`, `heft: "armful"`, `height: "knee"`, `verbs: ["step_on", "push", "carry", "sit"]`, `shot: "break"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 180`, `seats: {"height": 0.45, "each": 0.55, "back": "+x"}` (3 seats facing `-X` across the wide accessible floor toward the OTC shelf and pickup counter).
   - Where it stands: Placed directly in the unbaked reserved bay `WAITING_SEAT_POS = (3.40, 0.00, 1.95)` beneath the east waiting window (`sill 1.04 m`), leaving the `4.66 m` straight accessible route from `DOOR` (`+1.45, +4.00`) to `TILL_FRONT` (`+1.15, -0.05`) and `PICKUP_FRONT` (`-0.80, -0.05`) completely unobstructed.
   - When used: `[E] Sit` seats up to three players facing the dispensary counter; `[E] Carry` lets a player haul the bench out through the flush `1.52 × 2.32 m` accessible front doorway onto `PharmacyWalk`.
   - Before You, After You: Retired villagers and off-shift workers sit here for `30–90 s` waiting while their prescription bag is fetched from the rear pigeonholes (`-0.49, -2.31`), standing up to walk to `PICKUP_FRONT` or fleeing straight out `DOOR` if a shot or brawl erupts.
2. **Prescription Pickup & Consultation Nook Chair** (scene interaction marker at `PICKUP_FRONT` `(-0.80, 0.00, -0.05)` + scene seat marker on the baked nook chair `(-3.56, 0.44, -2.06)`)
   - Record: Scene seat marker (`m:<cx,cz>:consult_chair`, `y = 0.44 m`, facing `+X` across the consultation desk inside `NOOK_DOOR` at `-2.48, -0.35`) paired with the lowered accessible pickup deck (`y = 0.86 m`, `PICKUP_FRONT` at `-0.80, -0.05`, `1.95 m` clear of `TILL_FRONT`).
   - Where it stands: Immediately west of the pickup counter inside the acoustic-walled consultation nook (`x: -3.80..-1.85, z: -2.45..-0.35`, frosted west privacy window) and at the white pickup deck with two folded paper Rx bags (`-0.94` and `-0.68, -0.90`).
   - When used: Pressing `[E] Sit` in the consultation nook puts the player in the private side room out of sight from the street (`frosted` glass); pressing `[E] Pick up` / `Use` at `PICKUP_FRONT` when injured or bruised triggers a quick counter hand-off line from the pharmacist (and, once medicine/healing items hook into economy/medical, patches minor scrapes).
   - Before You, After You: Through mid-morning (`09:00–12:00`), villagers step into `NOOK_DOOR` (`CONSULT_POS = (-2.55, 0.00, -1.30)`) for a quiet word with the pharmacist before returning to `TILL_FRONT`; when the player leaves, the pharmacist returns behind the dispensary counter (`z = -1.75`).
3. **Rear Wholesale Delivery Carton** (`props/crate`, `like: "crate"`)
   - Record: `made_of: "wood"` (banded courier tote), `mass: 11.0`, `box: [0.46, 0.28, 0.36]`, `heft: "light"`, `height: "low"`, `verbs: ["step_over", "push", "carry", "throw"]`, `shot: "break"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "burns"`, `health: 45`.
   - Where it stands: Set along the clear `1.55 m` east staff passage just inside `BACK_DOOR` (`x = +3.02, y = 0.00, z = -3.10`), clear of `STOCK_DOOR` (`+1.40, -2.52`) and the `1.08 × 2.25 m` rear delivery threshold.
   - When used: Being `light` (`11 kg`), a player can kick it out of the way, pick it up (`[E] Carry`), or throw it (`[E] Throw`); hauling it out `BACK_DOOR` onto `PharmacyService` in sight of the pharmacist or assistant triggers a theft reaction (`word` / `call`).
   - Before You, After You: Between `08:15` and `09:00` the dispensary assistant carries incoming totes from `BACK_DOOR` through `STOCK_DOOR` (`+1.40, -2.52`) to the 3-tier stock rack (`-2.55, -3.49`); after `18:00`, empty return totes sit by the rear door for the morning van.

## What people say
Lines in the form of `mods/base/talk/talk.json`:

```json
{ "id": "mill_pharm_1", "job": ["Village pharmacist"], "hours": [8, 12], "text": "Half the boxes in my stock room were packed five kilometres down the road at Wendwater, shipped to the Circle, and sent all the way back out here in a van." },
{ "id": "mill_pharm_2", "job": ["Village pharmacist"], "text": "Step into the nook if you want a quiet word. Frosted glass keeps Main Street out of your business." },
{ "id": "mill_pharm_3", "job": ["Village pharmacist"], "mood": ["short"], "text": "Cipher lock on the stock room is there because the insurance man insisted, not because I enjoy punching six numbers with full hands." },
{ "id": "mill_pharm_4", "job": ["Village pharmacist"], "weather": ["rain", "storm"], "text": "Damp off the creek sets every bad knee in Tolvermill aching at once. We'll be out of heat rubs by four." },
{ "id": "mill_pharm_asst_1", "job": ["Dispensary assistant"], "hours": [14, 18], "text": "Day shift gets off the Wendwater coach and half of them come straight up here before they even take their lanyards off." },
{ "id": "mill_pharm_asst_2", "job": ["Dispensary assistant"], "text": "We kept the old west window with the amber jars when we widened the door. Otherwise nobody in the village believed it was still the same shop." },
{ "id": "mill_pharm_asst_3", "job": ["Dispensary assistant"], "mood": ["warm"], "text": "Take a seat on the east bench if there's a queue. Prescription side moves slower than the till, always has." },
{ "id": "mill_pharm_asst_4", "job": ["Dispensary assistant"], "hours": [18, 20], "text": "Shutter comes down at eight sharp. Anything after that and you're driving all the way inside the Collar." }
```

## Its sign
- Name over the door: `TOLVERMILL CHEMIST` (centred on the existing `6.72 × 0.38 m` blank sign frieze at `(0.0, 3.09, +4.03)` spanning both the older timber display window and the newer accessible entrance; no crosses or corporate lab logos, matching `art/mill_pharmacy.py`).
- Colours: Board `#334942` (deep slate-green matching `mill_pharmacy.py` `"sign"` and the `mill_town` family), cornice trim `#435d55`, lettering `#efe2be` (warm cream), subtle sub-line `DISPENSING & SUNDRIES` in `#d4b05a` (ochre-gold). Private freehold (`landlord: "private"`, no Megacorp plaque).
- Lettering: Traditional painted serif capitals on the older corniced board, lit softly in `#d8f0e4` from `08:00` to `20:00` along with the accessible canopy downlight strip (`#f2eedb`) over `DOOR`.

## What a player will try
1. Walk straight past `TILL_FRONT` down the `1.55 m` clear east passage (`x: +2.25..+3.80`) into the open rear stock room (`STOCK_DOOR` at `+1.40, -2.52`) to raid the wall-mounted dual-key steel controlled-medications cabinet (`-0.55, 1.18, -3.66`): Stepping behind the counter line and into the stock room triggers an immediate trespass/warning bark from the pharmacist (`temper_from: 0.5` confronts or calls police), while the steel cabinet itself (`made_of: "metal"`, `heft: "static"`) resists bullets and kicks with metallic sparks rather than popping open for free.
2. Smash the `2.60 m` traditional west timber display window (`OLD_WIN` at `-2.00`) or shoot the three amber apothecary bottles (`-2.55, -2.00, -1.45`) perched on the interior display ledge: The glass shatters cleanly (`glass`, `shatter`), sending waiting villagers off the east bench out the accessible `1.52 m` door (`flee` + `call`), while the `0.72 m` wainscot bulkhead beneath the window stays solid as crouch cover.
3. Duck out `BACK_DOOR` (`+3.02, -4.00`) during a pursuit and shoot the humming rear split-system HVAC condenser (`-2.20, 0.36, -4.31`) or try to squeeze through the high barred stock-room transom window (`-0.55, y 1.72..2.28`): The three vertical security bars (`alu`) and `0.56 m` height keep players out of the transom, while shooting the metal condenser kicks up sparks and a metallic clank (`metal` material `hit`) that alerts anyone inside the stock room and on `PharmacyService`.

Next: `staging/gemini/sheet_mill_store.md`.
