# Building Sheet: `mill_church`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 15.*

## Chosen
- **Block & trade keys**: `mill_church` stands in `mods/base/blocks/mill_falls.tscn` as building `"id": "church"` (`pos [96.5, 0.0, -60.0]`, `yaw: -90.0`, facing Main Street between the Village Green and the post-2005 Glebe duplex `house_4`). Used `base:mill_falls` as the `at` key with `only_near: true`. Because the church has no commercial shopfront and its tower double doors stand turned back open into the porch (`art/mill_church.py`), it is omitted from `mods/base/hours/shops.json` shutters (always walkable, with interior lamps lit at dusk via `LIGHTS`).
- **Jobs**: Split into `"Parish minister"` (`[8, 17]`, `share: 1`, `only_near: true`) and `"Church warden"` (`[9, 15]`, `share: 1`, `only_near: true`, tending the nave, brassware, noticeboard, and parish glebe boundary).
- **Baked pews & interactive markers**: `art/mill_church.py` bakes all fourteen pews (`PEW_ROWS = [3.0, 1.7, 0.4, -0.9, -2.2, -3.5, -4.8]`, `PEW_X = (0.8, 3.4)`, seat height `0.44 m`), the pulpit (`-3.3, -6.1`), lectern (`3.0, -6.3`), and altar (`0.0, -9.35`). Sitting binds directly to the baked pews via scene seat markers (`core/blocks/seat.gd`), while loose parish props sit cleanly in the wide under-tower porch (`z: +5.0..+10.0`) and side aisles (`x: ±3.4..±4.3`).

## Why it is here
Raised in white clapboard in the 1840s for Tolvermill's millers and riverside farm families, the parish survived the 1962 mill closure and the 1990s slump only by selling its north glebe paddock after 2005 for the affordable commuter duplex next door (`mill_glebe_duplex`). In 2030 the congregation is small and mostly grey-haired—augmented at harvest festival when Wendwater Laboratories sponsors the marquee on the Green—and the parish keeps its open porch doors unlocked all day as the one quiet room on Main Street with no till, no shift clock, and no camera dome overhead.

## Who works here
Rows for `mods/base/people/jobs.json`:

```json
{ "name": "Parish minister", "at": ["base:mill_falls"], "share": 1, "hours": [8, 17], "only_near": true },
{ "name": "Church warden", "at": ["base:mill_falls"], "share": 1, "hours": [9, 15], "only_near": true }
```

## Who lives here
Nobody (`homes.json`: omitted / `0`). The church is a single-level nave (`9.0 × 15.0 m`) and closed bell tower (`5.0 × 5.0 m`, spire to `20.3 m`) with no living quarters; the minister lives in one of the frame cottages along Main Street.

## Three things a player can use

1. **Nave Timber Pews** (`core/blocks/seat.gd` scene markers on all fourteen baked pews)
   - Record: Scene seat markers (`m:<cx,cz>:pew_<L|R>_<0..6>_<0..3>`, `y = 0.44 m`, `4` seats per `2.6 m` pew at `0.62 m` spacing along `x = ±1.15, ±1.77, ±2.39, ±3.01`, `z = zf + 0.225` for `zf in [3.0, 1.7, 0.4, -0.9, -2.2, -3.5, -4.8]`, all facing `-Z` down the red runner toward the chancel and altar).
   - Where it stands: Flanking the `1.6 m` centre aisle (`x: -0.8..+0.8`) in seven evenly spaced rows (`1.3 m` pitch, leaving `0.85 m` clear legroom in every row and `0.9 m` side aisles along both nave walls).
   - When used: Pressing `[E] Sit` places the player quietly in a pew looking toward the chancel, altar cross, and glowing east window (`EAST_WIN`); view turns freely, and drawing a weapon or hearing a gunshot stands every seated person straight up into the aisle.
   - Before You, After You: Retired villagers and off-shift workers step in through the open porch (`DOOR` at `0.0, +10.0`) between `09:00` and `16:00`, sit in the rear three rows for `40–120 s` out of the rain or heat, and walk back down the red runner to Main Street; if trouble follows them inside, they scramble down the side aisles (`x = ±3.85`) toward the porch.
2. **Tower Belfry Bell Pull** (scene interaction marker in the open under-tower porch at `(-1.65, 1.35, +7.50)`)
   - Record: Fixed pull-rope fixture hung against the north-west corner of the under-tower porch (`heft: "static"`, `made_of: "soft"` rope descending from the `3.6 m` plastered porch ceiling beneath the `10.5–12.7 m` louvred belfry).
   - Where it stands: Inside the `5.0 × 5.0 m` tower porch (`z: +5.0..+10.0`), clear of the open double door leaves (`x = ±0.83, z = +9.40`) and the `1.8 × 3.0 m` inner arch (`ARCH` at `0.0, +5.0`).
   - When used: Pressing `[E] Ring bell` pulls the sally and tolls a single deep bronze bell note from the belfry (`y = 11.5 m`, audible across the whole Village Green and Main Street); ringing it repeatedly outside midday hours draws the church warden to the porch with a sharp word and turns heads on the Green (`hears` curiosity, not a crime).
   - Before You, After You: At `09:00` and `12:00` the church warden walks into the porch, pulls the rope three slow times, and goes back inside the nave to straighten hymn books on the pew shelves; after the player leaves, the bell swings back to silence.
3. **Porch Timber Folding Chair & Pulpit Steps** (`props/chair` stack in the porch + walkable pulpit at `(-3.3, -6.1)`)
   - Record: Two loose parish hall chairs (`props/chair`, `made_of: "wood"`, `mass: 6.0`, `box: [0.45, 0.84, 0.46]`, `heft: "light"`, `height: "waist"`, `verbs: ["step_on", "push", "carry", "throw", "sit"]`, `shot: "break"`, `burned: "burns"`, `health: 27`, `seats: {"height": 0.45, "count": 1}`), paired with the baked `1.15 m` panelled pulpit (`PULPIT = (-3.3, -6.1)`) reached by its two real `0.18 m` and `0.36 m` rear timber steps.
   - Where it stands: Loose chairs tucked neatly against the east porch wall (`x = +1.85, z = +6.80` and `+7.60`), and the pulpit standing at the north-west corner of the `0.30 m`-high chancel step (`CHANCEL_Z = -7.0`).
   - When used: The porch chairs can be sat in, carried out onto the front step (`0.0, +10.4`), or hurled during a brawl; walking up the two rear steps behind `PULPIT` puts the player elevated behind the `1.15 m` panelled drum (`waist` cover) facing the entire nave and open porch arch (`ARCH`).
   - Before You, After You: Between `10:00` and `11:30` the minister stands beside the lectern (`+3.0, -6.3`) or pulpit sorting notes before walking down to `mill_store` for lunch; the warden sets a porch chair by the open double door on dry afternoons to watch the Green.

## What people say
Lines in the form of `mods/base/talk/talk.json`:

```json
{ "id": "mill_minister_1", "job": ["Parish minister"], "hours": [8, 12], "text": "Door stays propped open till dusk. You don't have to believe a word to sit out of the rain for ten minutes." },
{ "id": "mill_minister_2", "job": ["Parish minister"], "text": "We sold the north glebe field so working families could build that duplex past the hedge. Better neighbours than a car park, even if the vestry argued for a year." },
{ "id": "mill_minister_3", "job": ["Parish minister"], "mood": ["warm"], "text": "People drive out from the AC just to stand under a roof that isn't wired to a municipal feed. Quiet's getting rarer than stone." },
{ "id": "mill_minister_4", "job": ["Parish minister"], "mood": ["short"], "text": "If you're going to start something, take it past the lych-line onto Main Street. These boards are a hundred and eighty years old." },
{ "id": "mill_warden_1", "job": ["Church warden"], "hours": [9, 13], "text": "Polished the brass candlesticks before ten and wiped muddy boot prints off the runner twice already. Same as every Tuesday." },
{ "id": "mill_warden_2", "job": ["Church warden"], "text": "Leave the bell rope in the porch alone unless it's noon or somebody's getting married. Half the village thinks the dam's gone if it rings at three." },
{ "id": "mill_warden_3", "job": ["Church warden"], "weather": ["rain", "storm"], "text": "Spire's held through worse gales than this since eighteen forty-something. Tower louvres rattle a bit, that's all." },
{ "id": "mill_warden_4", "job": ["Church warden"], "mood": ["short"], "text": "Megacorp offered to sponsor new floodlights for the steeple at harvest festival. Told them white clapboard does fine with moonlight." }
```

## Its sign
- Name over the door: Small glass-fronted dark-oak parish noticeboard stood on twin timber posts just south of the tower front step (`x = +2.45, z = +10.55` in church local space, keeping the `1.6 m` tower door clear): `TOLVERMILL PARISH CHURCH` / `OPEN DAILY · ALL WELCOME`. No sign board is bolted onto the white clapboard tower itself, preserving the plain pointed board over `DOOR` (`art/mill_church.py`).
- Colours: Oak frame `#4c331f` (matching `pew_end`), dark backing felt `#1c1a18`, gilt serif header `#b8913a` (matching `brass`), cream notice slip `#f4f1ea` (`cloth`). Private parish land (`landlord: "private"`).
- Lettering: Traditional incised serif capitals on the wooden header rail with pinned paper service times below, lit only by the warm spill from the porch lamp (`0.0, 3.0, +7.5`).

## What a player will try
1. Ride a motorcycle straight up the `0.10 m` front stone step (`z = +10.4`), through the open `1.6 × 2.8 m` tower door and `1.8 × 3.0 m` inner arch, and blast straight down the `1.6 m` red-runner centre aisle up onto the `0.30 m` chancel step: Because both openings and the centre aisle are clear and wide (`>= 1.6 m`), a bike fits straight down the nave right up to the chancel rail gap (`x: -1.35..+1.35`) before the solid `0.30 m` chancel step and `ALTAR` (`-9.35`) stop it—clearing every seated villager out of the pews into the side aisles in panic (`car_close` / `flee`).
2. Hold out inside the panelled pulpit (`-3.3, -6.1`, `1.15 m` solid drum) or behind the `1.0 m`-high altar (`0.0, -9.35`) during a police firefight: Both provide solid waist-high timber cover down the full `15 m` nave, and the `0.97 m`-high solid pew backs break up incoming lines of fire, while the church has only one exit (`ARCH` -> `DOOR`)—forcing a player who bunkers down at the chancel either to fight back down the aisle or dash through the side aisles (`x = ±3.85`) when officers push through the porch.
3. Ring the belfry bell rope in the porch at `02:00` in the morning or shoot out the four tall glowing side windows (`WINDOWS` at `sill 1.3..4.3 m`): Pulling the rope wakes the whole village green with a booming toll (drawing curious or angry barks from nearby night walkers), while firing at the tall nave windows shatters the solid panes (`glass` collision boxes at `art/mill_church.py` lines 117 and 128) with loud ringing glass breaks and alerts Main Street (`hears.crime: 30 m`).

Next: `staging/gemini/sheet_mill_homes.md`.
