# Building Sheet: `fire_station` (Port Accord Fire Station)

## Chosen
- **Block**: `base:fire_station` (`mods/base/blocks/fire_station.json`, title `"Fire Station"`).
- **Structures & exact layout** (read directly from `mods/base/blocks/fire_station.json`):
  - **`engine_house`** (`pos [-6, 0, -7]`, `34 × 7.5 × 24 m` red-brick `#9a4a3a` apparatus house, `enterable: true`, `#8a8780` concrete floor, pale stone bay piers & lintel `#e4e0d4`, gold `#d9b23a` `sign_board` over **three open `7.0 × 4.8 m` south engine bays** and a `1.6 × 2.3 m` east crew door):
    - **Apparatus bays**: open front floor flanked by two west equipment `shelf` racks, a spare `tire`, and east `crate` / `barrel` gear stacks; out on the yellow-striped apron (`z = 14`) stand **two awake `base:fire_engine` pumpers** (`[-17, 0.3, 14]`, `[-6, 0.3, 14]`) and a fire-red chief's `base:pickup` (`[5, 0.3, 14]`, `#b3261e`), with `cone` × 2 at the kerb (`z = 34`).
    - **Rear crew quarters** (behind the `z = -7` interior wall with two `1.4 m` doorways, divided at `x = -2`):
      - **West mess & dayroom**: two four-chair `table`s (8 `chair`s), `counter`, `sofa`, `fridge`, and `stove`,
      - **East gear & bunk room**: six turnout `locker`s (`x = -1.2..+3.55`) and three on-call `bed`s (`x = 8.5, 10.5, 12.5`).
  - **`watch_room`** (`[19, 0, 4]`, `12 × 5 × 12 m` brick annex with south front door and exterior `bench` at `[22, 0.45, 12]`).
  - **`drill_tower`** (`[20, 0, -12]`, `6 × 19 × 6 m` five-storey brick hose-drying & ladder drill tower overlooking the north-east gravel training yard stocked with `barrel` × 2, stacked `crate` × 3, `plank`, and `tire`).
  - **`siren_pole` & `siren`** (`[13.5, 9, 13]`, `9 m` steel mast carrying a brass-yellow `#c9a23a` klaxon siren) and `dumpster` at `[-28, 0.7, -8]`.
- **Jobs**: preserves the existing `Firefighter` row verbatim from `mods/base/people/jobs.json` line 37 (`[8, 20]`) and adds a matching night-watch shift (`[20, 8]`) plus a watch-room dispatcher so the `stove`, `bed`s, and `watch_room` stay genuinely alive round the clock.
- **Currency**: omitted / relative only; no real-world departments, brands, or people.

---

## Why it is here (Star Trek V)

Port Accord's municipal fire brigade built this three-bay brick house and its `19 m` hose-drying tower during the Works expansion — back when the Yards' timber mills, oil wharves, and tenement courts burned every second winter — and kept every bay wide enough (`7.0 × 4.8 m`) for modern pumpers. In 2030, despite Port Accord's AI camera grid spotting smoke plumes within seconds, MRMC has never convinced the city's insurers to trust autonomous fire trucks on narrow Eastfield terraces or inside chemical fires near the docks. Human crews still cook stew on the rear `stove`, sleep in boots beside three `bed`s behind six turnout `locker`s, and roll two loud red engines straight out across the yellow apron grid whenever the `9 m` pole siren howls.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (first row verbatim from `mods/base/people/jobs.json` line 37):

```json
[
  { "name": "Firefighter", "at": ["base:fire_station"], "share": 1, "hours": [8, 20] },
  { "name": "Night-watch firefighter", "at": ["base:fire_station"], "share": 1, "hours": [20, 8] },
  { "name": "Fire watch officer", "at": ["base:fire_station"], "share": 1, "hours": [7, 19] }
]
```

*(Day and night-watch firefighters rotate 12-hour shifts across the three apparatus bays, the rear mess `stove`/`table`s, the three `bed`s, and afternoon ladder drills in the rear gravel yard beneath `drill_tower`; the watch officer staffs `watch_room` (`[19, 0, 4]`) logging hydrant tests, checking city camera-grid fire alerts, and stepping out to the south `bench` between calls.)*

---

## Who lives here

Nobody has a permanent home address in `base:fire_station` (not listed in `mods/base/people/homes.json`), though night-watch firefighters sleep on the three east-wing `bed`s between midnight calls and keep spare boots inside the six turnout `locker`s along the north wall.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The two parked fire engines (`base:fire_engine`) and red chief's pickup (`base:pickup`) on the yellow-striped apron**
   - **Where**: lined nose-out on the `#77777a` / `#d9b23a` painted apron directly in front of the three `7.0 × 4.8 m` open bays (`[-17, 0.3, 14]`, `[-6, 0.3, 14]`, and `[5, 0.3, 14]`, all `asleep: false`).
   - **When used**: climb into either heavy pumper (`enter` verb) to drive a massive ramming-weight emergency rig with working siren/horn straight out into Port Accord traffic — or use the red `#b3261e` utility pickup for a fast off-road getaway without drawing the sluggish turning circle of a full engine.
   - **Before You, After You**: before you walk onto the yellow grid lines in the morning, a firefighter walks down the flank of the west pumper checking hose couplings and kicking the spare `tire` back inside bay 1; after you leave (without stealing a truck), another crew member pulls `cone` back to the kerb edge and checks the mirror on the red pickup.

2. **The walk-in rear crew mess & kitchen (`stove`, `fridge`, `table` × 2, `sofa`, `chair` × 8)**
   - **Where**: inside the west rear partition of `engine_house` (through the west `1.4 m` door in the `z = -7` wall): two four-seat dining tables (`[-13.5, -9.3]` and `[-6.5, -8.5]` local), `sofa` (`[-9.5, -11.27]`, `seats` at `0.42 m`), `counter`, `fridge`, and `stove` (`heavy` 55 kg).
   - **When used**: sit (`[E] Sit`) on the sagging dayroom `sofa` or any of the eight mess `chair`s (`light` 6 kg) to listen to station chatter and wait out rain, or grab a hot bowl off the crew `stove` / cold bottle from the `fridge` (restoring health/stamina, earning an amused eyebrow from the crew if you walk in off the street without knocking).
   - **Before You, After You**: before you push through the `1.4 m` rear door at midday, two firefighters sit across the east mess table eating lunch while a third stirs a pot at `stove`; after you leave, one clears plates to `counter` and slumps onto `sofa` until the watch-room intercom crackles.

3. **The turnout `locker` bank, crew `bed`s & rear gravel drill yard (`drill_tower`, `crate` × 3, `barrel` × 2, `plank`)**
   - **Where**: east rear bunk room inside `engine_house` (six `locker`s `heavy` 60 kg + three `bed`s `armful` 40 kg, `seats` at `0.50 m` along the long side per `docs/objects.md`) and the north-east training yard (`[26, 0, -24]`) at the foot of the `19 m` red-brick `drill_tower` (`barrel` × 2, stacked `crate` × 3, `plank`, `tire`).
   - **When used**: inspect the six turnout `locker`s for heavy fire-resistant coat gear or sit/rest on the edge of a crew `bed`; out in the rear drill yard, stack `crate`s and `plank` (`light` 8 kg) as makeshift ramps or obstacles for vehicle/parkour stunts beside the `19 m` tower.
   - **Before You, After You**: before you step round the east side door into the gravel yard, a firefighter drags `tire` across the gravel behind `drill_tower` running endurance drills; after you head back out toward the street, they lean `plank` against `crate` and walk back into `watch_room` for water.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "fire_day_1",
      "job": ["Firefighter"],
      "hours": [8, 20],
      "text": "Keep your car clear of the yellow grid lines. When that pole siren drops, twenty tonnes of red steel isn't waiting for you to reverse."
    },
    {
      "id": "fire_day_2",
      "job": ["Firefighter"],
      "text": "City cameras spot a bin fire in three seconds flat, which is lovely until they send both engines out for somebody's barbecue in Lowside."
    },
    {
      "id": "fire_day_3",
      "job": ["Firefighter"],
      "mood": ["warm"],
      "text": "Nineteen-metre brick tower out back is for drying canvas hoses, not jumping off. Though half the apprentices have tried."
    },
    {
      "id": "fire_day_4",
      "job": ["Firefighter"],
      "saw": "crime",
      "text": "Oi! Step down off that engine! Stealing a fire truck in the AC gets armed response before you clear the apron!"
    },
    {
      "id": "fire_night_1",
      "job": ["Night-watch firefighter"],
      "hours": [20, 8],
      "text": "Three bunks in the back room, boots lined up beside the lockers. You learn to sleep with one ear on the siren mast."
    },
    {
      "id": "fire_night_2",
      "job": ["Night-watch firefighter"],
      "weather": ["rain", "storm"],
      "text": "Wet nights are quiet for house fires and awful for motorway pile-ups on the Cutting."
    },
    {
      "id": "fire_night_3",
      "job": ["Night-watch firefighter"],
      "mood": ["short"],
      "text": "Dayroom's for the watch, not wanderers off the pavement. Take your business back out through the bay."
    },
    {
      "id": "fire_night_4",
      "job": ["Night-watch firefighter"],
      "mood": ["warm"],
      "text": "MRMC pitched a driverless pump engine to the council last year. Couldn't get a hose round a parked van in Eastfield, so we're still here."
    },
    {
      "id": "fire_watch_1",
      "job": ["Fire watch officer"],
      "hours": [7, 19],
      "text": "Four hydrants on this block alone — half the drivers in Port Accord treat them like bumper stops."
    },
    {
      "id": "fire_watch_2",
      "job": ["Fire watch officer"],
      "text": "Watch room logs every call from the Plat to Damhead. If the red pickup's gone, the chief's out arguing with the Works Board."
    },
    {
      "id": "fire_watch_3",
      "job": ["Fire watch officer"],
      "mood": ["short"],
      "text": "Don't touch the siren switch on the mast. One false blast and half the Circle stops dead in the junctions."
    },
    {
      "id": "fire_watch_4",
      "job": ["Fire watch officer"],
      "mood": ["warm"],
      "text": "Bench outside the watch room gets the afternoon sun. Best seat on the block when the bays are quiet."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **PORT ACCORD FIRE BRIGADE — STATION 1** (mounted on the `14.0 × 1.0 m` gold-painted `sign_board` at `y = 5.9 m` above the `#e4e0d4` stone bay lintel of `engine_house`, paired with a smaller cast-enamel `WATCH ROOM` plaque over the south door of `watch_room`).
- **Colours (hex)** (strictly matching `mods/base/blocks/fire_station.json`):
  - Sign board & apron grid stripes: `#d9b23a` (brigade gold-yellow)
  - Lettering & engine house trim: `#5c161e` / `#9a4a3a` (station brick red) and `#b3261e` (appliance red)
  - Dressed bay lintel & six bay piers: `#e4e0d4` (pale limestone)
  - Siren housing on `9 m` pole: `#c9a23a` (weathered brass)
- **Lettering**: heavy municipal grotesque sans-serif capitals painted dark crimson on the `14 m` brigade-gold fascia board, legible straight across the `30 m`-deep apron even through mist or spray.

---

## What a player will try (the What If rule)

1. **Hijacking one of the two parked `base:fire_engine` rigs right off the yellow apron (`[-17, 14]` or `[-6, 14]`) and blasting straight back into `engine_house` through a `7.0 × 4.8 m` open bay**: Every bay opening is `7.0 m` wide by `4.8 m` tall, so you can drive an entire fire engine — or a stolen bus — straight inside the apparatus house, smashing through `shelf`, `crate`, and `barrel` before stopping against the `z = -7` brick crew-quarters partition while firefighters scatter through both `1.4 m` rear doors and hit the watch-room alarm.
2. **Setting a car on fire right on the Fire Station's own yellow apron or knocking loose all four street hydrants (`street_mix: hydrant: 4`)**: Setting a vehicle ablaze directly in front of Station 1 creates peak systemic comedy — firefighters sprint out of the mess room and bays straight into the smoke, while clipping the four block hydrants at over `3.9 m/s` (`loose_at` for `hydrant`, `docs/objects.md`) knocks them loose (and triggers water jets once `objects.md` job 10 lands) turning the entire apron into a geyser field.
3. **Sprinting into the rear crew mess (`stove`, `sofa`, `bed` × 3) during a police chase to barricade the two `1.4 m` interior doors with loose `table`s (`30 kg`) and `chair`s (`6 kg`)**: Because every piece of crew furniture inside `engine_house` is a real physics prop (`table` `armful` 30 kg, `chair` `light` 6 kg, `sofa` `heavy` 50 kg, `bed` `armful` 40 kg), a player can shove `sofa` or `table` across the `1.4 m` doorway in the `z = -7` wall to slow down pursuing officers — while still keeping a clean back-escape out the east `1.6 × 2.3 m` side door into the rear drill yard behind `drill_tower`.

Next: staging/gemini/sheet_hospital.md.
