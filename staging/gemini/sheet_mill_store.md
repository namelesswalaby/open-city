# Building Sheet: `mill_store`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 13.*

## Chosen
- **Block & trade keys**: `mill_store` stands in `mods/base/blocks/mill_falls.tscn` as building `"id": "store"` (`pos [89.0, 0.0, -9.5]`, `yaw: -90.0`, facing Main Street directly opposite the east end of the covered bridge and the mill's gravel yard). Used `base:mill_falls` as the `at` key with `only_near: true`, mapped to the existing `"shop"` trade in `mods/base/hours/shops.json` (`open: [8, 18]`, `sign: "#ffe6a0"`, keeper stood behind the east counter `CX = 3.4`).
- **Jobs & upstairs household**: Split staff into `"Village storekeeper"` (`[7, 18]`, opening early to sweep under the tin awning and light the west cast-iron stove in wet weather) and `"General store clerk"` (`[10, 18]`, working the midday counter and restocking tins). Because `mill_store` is a full two-storey `13 × 12 m` building (`EAVES = 6.6 m`, closed upper storey with six upper windows), the storekeeper household of `2` lives in the upstairs flat (counted in `base:mill_falls`'s single `homes.json` total alongside `sheet_mill_homes.md`).
- **No baked loose duplicates**: `art/mill_store.py` bakes the L-shaped east counter (`CX = 3.4`), till, scales, four shelf runs, two front barrels (`-1.6, 4.6` and `-2.4, 4.9`), two front sacks (`1.4, 4.9` and `1.9, 4.6`), and west cast-iron stove (`-4.2, -1.5`). Loose interactive props sit clear on the wide wooden verandah under the `1.9 m` tin awning and in the wide west/centre floor bays (`x: -5.4..-3.2, z: +0.5..+3.5` and `x: -0.6..+1.6, z: -2.0..+2.0`).

## Why it is here
Built facing the covered bridge in the nineteenth century so farmers hauling grain to the grist mill could trade for salt, ironware, and dry goods before turning home. It stood shuttered for twenty-five years after closing in 1979, then reopened when Wendwater Laboratories brought paypackets back to Tolvermill in 2004; today the Rendle family owns the freehold, lives above the shop, and sells tinned food, work gloves, lamp bulbs, and mill-ground flour bags to villagers who refuse to drive down the motorway to Mega Mart.

## Who works here
Rows for `mods/base/people/jobs.json` (paired with `"base:mill_falls": { "store": "shop" }` in `mods/base/hours/shops.json`, open `[8, 18]`):

```json
{ "name": "Village storekeeper", "at": ["base:mill_falls"], "share": 1, "hours": [7, 18], "only_near": true },
{ "name": "General store clerk", "at": ["base:mill_falls"], "share": 1, "hours": [10, 18], "only_near": true }
```

## Who lives here
`2` residents (the storekeeper's household) live in the closed upper storey (`y = 3.8..6.6 m`) above the shop. Because `homes.json` holds one number per block kind, these `2` residents are folded into `base:mill_falls`'s combined total (`sheet_mill_homes.md`).

## Three things a player can use

1. **Verandah Porch Bench** (`props/bench`, `like: "bench"`)
   - Record: `made_of: "wood"`, `mass: 40.0`, `box: [1.70, 0.88, 0.59]`, `heft: "armful"`, `height: "knee"`, `verbs: ["step_on", "push", "carry", "sit"]`, `shot: "break"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 180`, `seats: {"height": 0.45, "each": 0.55, "back": "-z"}` (3 seats facing `+Z` across Main Street toward the covered bridge and mill yard).
   - Where it stands: Under the `1.9 m`-deep front tin awning against the south face beneath the west display window (`x = -3.90, y = 0.00, z = +6.48`), sheltered completely by the roof (`AZ = +7.90`) and clear of the `1.6 m` front door (`x = 0.0`) and awning posts (`x = -6.0, -2.0`).
   - When used: Offers `[E] Sit` under cover in rain or sunshine with an unobstructed view of every car crossing the covered bridge; `[E] Carry` drags the bench out onto Main Street or in front of the `post_box` just south-west (`82.5, -2.0`).
   - Before You, After You: Retired mill hands and off-shift walkers sit here for `30–120 s` in rain and clear weather alike (roofed, so rain does not unseat them), watching the mill wheel across the road and greeting neighbours walking into the store.
2. **Loose Provision Barrel** (`props/barrel`, `like: "barrel"`)
   - Record: `made_of: "wood"` (iron-banded dry-goods barrel), `mass: 25.0`, `box: [0.60, 0.90, 0.60]`, `heft: "armful"`, `height: "waist"`, `verbs: ["vault", "climb", "push", "carry"]`, `shot: "break"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 112`.
   - Where it stands: Two loose barrels beside the baked door pair on the front porch east bay (`x = +3.90, y = 0.00, z = +6.60`) and inside the clear west-side aisle near the cast-iron stove (`x = -4.20, y = 0.00, z = +1.40`).
   - When used: At `25 kg` (`armful`), a player can slide them across the timber floorboards or `[E] Carry` them out through `DOOR` (`1.6 × 2.5 m`) to barricade the bridge mouth or use as waist-high cover during a street shootout; shooting them splinters the staves (`health: 112`).
   - Before You, After You: Between `07:15` and `08:00`, the storekeeper steps onto the porch to check the awning barrels before opening; during the day, browsers stop beside the central free-standing shelf (`-2.0, -1.25`) and the loose stove-side barrel (`wait: [10, 40]`).
3. **Cast-Iron Stove Warm-Up Chair & Counter Scales** (`props/chair` beside stove + scene interaction marker at `COUNTER_FRONT` `(2.0, 0.0, 1.0)`)
   - Record: Two loose timber chairs (`props/chair`, `made_of: "wood"`, `mass: 6.0`, `heft: "light"`, `verbs: ["step_on", "push", "carry", "throw", "sit"]`, `health: 27`, `seats: {"height": 0.45, "count": 1}`) flanking the cast-iron stove (`-4.2, -1.5`), paired with the counter standing mark `COUNTER_FRONT (2.0, 1.0)` facing the brass scales (`3.4, -3.0`) and iron till (`3.4, +1.4`).
   - Where it stands: Chairs angled toward the cast-iron stove in the open west floor bay (`x = -4.55, z = -0.35` and `x = -3.35, z = -1.95`), clear of the west wall shelves (`IW..IW+0.5`) and free-standing central shelf (`-2.6..-1.4`).
   - When used: `[E] Sit` puts the player warm beside the stove in storm or fog; walking into a `6 kg` chair kicks it across the planked floor, or `[E] Throw` hurls it straight through one of the `2.6 × 2.0 m` front display windows; talking at `COUNTER_FRONT` triggers the storekeeper's shop lines (`role: "keeper"`).
   - Before You, After You: In wet or foggy weather, `Retired` and `Out of work` villagers drift through `DOOR` and take the stove chairs for `40–120 s` while the storekeeper stands behind `CX = 3.4` (`back: 1.2 m` off the east shelves) weighing sacks on the scales until closing time at `18:00`.

## What people say
Lines in the form of `mods/base/talk/talk.json`:

```json
{ "id": "mill_store_keeper_1", "job": ["Village storekeeper"], "hours": [7, 11], "text": "Shut in seventy-nine, opened back up when Wendwater put the road in. Same floorboards, same stove, newer tins." },
{ "id": "mill_store_keeper_2", "job": ["Village storekeeper"], "text": "People drive right past Mega Mart on the way home just to buy lamp oil and nails off a counter that doesn't beep at them." },
{ "id": "mill_store_keeper_3", "job": ["Village storekeeper"], "mood": ["short"], "text": "Upper floor's our flat, not a stockroom—and there's no stair through the ceiling anyway, so stop looking." },
{ "id": "mill_store_keeper_4", "job": ["Village storekeeper"], "weather": ["rain", "storm"], "text": "Pull a chair up by the iron stove if you're soaked. Tin awning keeps the worst off, unless the wind comes straight off the bridge." },
{ "id": "mill_store_clerk_1", "job": ["General store clerk"], "hours": [10, 14], "text": "We still bag a shelf of Tolvermill Flour fresh from the miller's family across the bridge. Half the city folk buy it for the paper sack." },
{ "id": "mill_store_clerk_2", "job": ["General store clerk"], "text": "Scales on the far end of the counter are older than the bridge timbers. Never needed a software update once." },
{ "id": "mill_store_clerk_3", "job": ["General store clerk"], "mood": ["warm"], "text": "Barrels by the door are real oak—watch your shins if you come in fast out of the bright sun." },
{ "id": "mill_store_clerk_4", "job": ["General store clerk"], "hours": [16, 18], "text": "Shutters drop at six sharp. If you need milk after that, you're walking to Oxgate or begging at the cafe." }
```

## Its sign
- Name over the door: `RENDLE'S GENERAL STORE` (painted across the existing `8.0 × 0.8 m` dark-red fascia board at `(0.0, 3.75, +6.06)` directly above the tin awning; subtle ghost lettering `CORN · SEED · PROVISIONS` faded on the pale gable clapboards above the upper windows).
- Colours: Board `#7a2e24` (matching `mill_store.py` `"sign"` barn-red), cornice trim `#f3efe6` (painted cream-white), lettering `#efe2be` (warm cream), thin gold pinstripe `#d4b05a`. Private freehold (`landlord: "private"`, no Megacorp plaque).
- Lettering: Tall nineteenth-century painted serif capitals with a narrow sub-line `EST. 1864 · REOPENED 2005`, lit warmly in `#ffe6a0` from `08:00` to `18:00` while the store's windows glow at night via `StoreGlass` (`mill_falls.tscn`).

## What a player will try
1. Speed straight off the covered bridge (`BridgeRoad`) and smash into the `1.9 m`-deep tin awning and its four solid timber posts (`x = -6.0, -2.0, +2.0, +6.0` at `z = +7.8`): The awning posts and stone footing stop a heavy crash dead before the bumper reaches the `1.6 m` door, throwing anyone seated on the verandah bench and shattering the twin `2.6 m` front display windows (`glass`, `shatter`) while `StoreGlass` stays lit inside.
2. Ram the shut front shutter after `18:00` with a pickup at `>= 5.0 m/s` (`shops.json` `lock.rammed: 5.0`) or shoot it twice (`least: 20, health: 50`) to break in after hours: The shutter breaks open across host and guests, ringing `shop_bell.wav` for `60 s` right across Main Street (well within `hears.crime: 30 m` of `cafe`, `house_1`, and the Green), flagging `break_in` and `trespass` if any villager or late-shift walker is within sight.
3. Duck inside during a shootout and weave around the free-standing `1.6 m`-tall centre shelf (`x: -2.6..-1.4, z: -3.5..+1.0`) and L-shaped east counter (`CX = 3.4`): Because `mill_store` has only one public doorway (`DOOR` at `0.0, +6.0`, no rear door), a player who holes up behind the counter can use the solid timber counter and central shelving as full cover (`waist`/`head` height), but has to fight or sprint back out past the awning posts—or vault out a shattered `2.6 m` front display window (`sill 0.7 m`)—to escape.

Next: `staging/gemini/sheet_mill_works_shelter.md`.
