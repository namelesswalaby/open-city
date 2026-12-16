# Building Sheet: `station_under` (South Ditch Underground Station)

## Chosen
- **Block**: `base:station_under` (`mods/base/blocks/station_under.tscn`, stood by `core/lines.gd` at **South Ditch**, `7.4 m` beneath the Plat's south gate where the old South Ditch railway trench was boxed over during the motorway years, `mods/base/lore/city.md` lines 61–66).
- **Models & scene** (`art/metro_station.py`, zero on the rail floor at the middle of the hall, `+Z` along the line, `+X` right):
  - **Street entrances (`y = 7.4 m`)**: twin pavement stair wells clear of the street kerb — `Stair` (east/right pavement, covered by the sloping glass `Canopy`) and `StairLeft` (west/left pavement, turned half round), each flanked by railings, a teal `#2f6f6a` roundel post, and lit `SignRight`/`SignLeft` station portals (`station_sign.gd`) — plus the glass street-level pavilion of the working **passenger lift** (`LiftShaft`, `Lift` running `6.4 m` down to the right ticket hall via `core/blocks/lift.gd` with `station_lift_car.glb` and sliding glass `station_lift_door.glb`).
  - **Twin subterranean ticket halls (`y = 1.0 m`, `8.0 × 20.4 m` beside each platform)**: reached via 40-step straight `1:2` concrete stairs (`Stair`/`StairLeft`) or the right-hand lift, each fitted with **six ticket machines** (`#3b4752` steel cabinets with `#16263a` screens and `#3fd07a` green tap readers), a **`4.2 × 2.0 m` transit line map** on the end wall (teal Ditch line crossing the `#c0503a` terracotta line), a **terracotta `#7a3b2a` corner kiosk** with timber counter and overhead light band, and **five `1.0 m` fare-gate lanes** (six steel cabinets, green `#3fd07a` readers, glass paddles) opening onto the platform.
  - **Platform hall (`station_hall.glb`, `80 × 20.4 × 5.0 m`)**: twin standard-gauge tracks between two `68 m × 6.88 m` tiled side platforms (`y = 1.0 m`, `#d9b23a` yellow edge strip `6 cm` from train doors, `4 m` end ramps down to track level), cream `#d8d3c4` tile walls with a `#2f6f6a` Ditch-teal stripe, six fixed `2.0 m` wooden wall benches (three per platform at `0.45 m` seat height), twin hanging departure boards (`BoardRight` / `BoardLeft`), and continuous warm-white ceiling lights (`Lamp1..6`, `TicketLamp1..4`).
- **Currency**: omitted / relative only; no real-world transit systems, brands, or people.

---

## Why it is here (Star Trek V)

When the Cutting motorway took the old 1856 railway trench in the 1960s, the city kept two electrified tracks against the north retaining wall, boxed the Plat stretch over to give the street back to traffic, and sank South Ditch station `7.4 m` below the pavement so clerks, shoppers, and Yards workers could drop straight from the south gate onto the three-stop Ditch line (`Yards` — `South Ditch` — `College Hill`). In 2030 the trains themselves are driverless MRMC stock running on clockwork headways, yet South Ditch still keeps human station wardens and twin corner kiosks underground because automated fare gates jam in wet weather, commuters still want a hot tea and a paper before climbing forty steps into the wind, and somebody has to fish dropped bags off the `1.0 m` track pit before a train rolls out of the tunnel.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/people.json` and `mods/base/hours/traffic.json`):

```json
[
  { "name": "Station warden", "at": ["base:station_under", "base:station_open"], "share": 2, "hours": [6, 22] },
  { "name": "Station kiosk vendor", "at": ["base:station_under"], "share": 2, "hours": [6.5, 19.5] },
  { "name": "Night track cleaner", "at": ["base:station_under", "base:station_open"], "share": 1, "hours": [22, 6] }
]
```

*(Station wardens patrol the twin ticket halls, clear jammed glass paddles at the five fare gates, reset the lift call panel when it sticks, and blow a whistle whenever anyone steps over the yellow `#d9b23a` edge line; kiosk vendors staff the terracotta `#7a3b2a` corner booths selling transit passes, newspapers, umbrellas, and flask coffee through the morning and evening peaks; the night cleaner sweeps platforms, empties bins, and hosing-washes the forty stair treads while the overnight trains thin out.)*

---

## Who lives here

Nobody lives in `base:station_under` (not listed in `mods/base/people/homes.json`), though on storm nights a handful of late-shift riders and people waiting out the rain linger on the six warm-lit wooden platform benches (`y = 1.0 m`) where the wind off the Wend cannot reach.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The working glass passenger lift (`Lift`, `LiftShaft`, `station_lift_car.glb`)**
   - **Where**: street-level glass box on the east pavement beside `Canopy` (`(15.9, 7.4, 12.0)`) descending `6.4 m` straight into the far corner of the right-hand ticket hall (`(15.9, 1.0, 12.0)`, call panel with glowing green button beside the `-X` sliding glass door).
   - **When used**: ride smoothly between street level and the subterranean ticket hall (driven on the trains' clock by `core/blocks/lift.gd`) without climbing forty steps — or step inside right as the sliding glass `station_lift_door` closes to shake a foot pursuer on the pavement above.
   - **Before You, After You**: before you arrive on the pavement, an older shopper with a bag waits by the glass box watching the lit car rise up the concrete shaft; after you step out at the bottom landing, a commuter steps straight past you into the car with a folded umbrella before the glass leaf slides shut.

2. **The six ticket-hall fare machines, network map & terracotta corner kiosk (`station_hall.glb`)**
   - **Where**: inside both `8.0 × 20.4 m` subterranean ticket halls — six `#3b4752` machines along the outer tiled wall, the `4.2 × 2.0 m` white line map on the end wall (`z = ±6.0`), and the `#7a3b2a` kiosk counter (`2.6 m` wide, wood top) tucked in the corner beside the map.
   - **When used**: tap a ticket machine (`screen` / `#3fd07a` pad) to top up a Ditch fare card, read the wall map to check every stop on the Ditch and crossing lines, or buy a quick paper cup of coffee or rain-day snack over the terracotta kiosk counter before passing through the five fare-gate lanes.
   - **Before You, After You**: before you walk off the bottom step of `Stair`, two office clerks queue at machines 2 and 3 tapping cards while a College Hill student leans on the kiosk counter paying for a bun; after you pass through the fare gates, the kiosk vendor straightens a stack of Port Accord papers under the overhead light strip.

3. **The six platform benches (`y = 1.45 m`) & live departure boards (`BoardRight`, `BoardLeft`)**
   - **Where**: bolted against the cream-and-teal tiled platform back walls (`z = -24, -6, +26` on the right platform; `z = -26, +6, +24` on the left platform — each `2.0 m` wide at `0.45 m` above the platform, offering 3 seats per bench under `docs/objects.md`), opposite the twin dark departure boards (`BoardRight`/`BoardLeft`) and the `#d9b23a` yellow track edge.
   - **When used**: sit (`[E] Sit`) to watch the next Ditch train pull in from the dark tunnel mouth (`±40 m`) with `6 cm` door clearance against the platform edge, check `BoardRight` for the next train to Yards or College Hill, and step aboard seamlessly when the doors part.
   - **Before You, After You**: before you clear the five fare gates, three waiting riders sit spaced along the middle platform bench glancing up at `BoardRight` as the tunnel rails begin to hum; after you board or walk back upstairs, the next wave of arrivals pours out of the car doors and funnels straight toward the five glass-paddle gates.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "ditch_warden_1",
      "job": ["Station warden"],
      "text": "Mind the yellow tile. Those driverless MRMC cars glide in at forty and don't slow down for a dropped phone."
    },
    {
      "id": "ditch_warden_2",
      "job": ["Station warden"],
      "text": "East stair's got the glass canopy; west stair's open to the sky. If you're carrying boxes, take the glass lift on the right."
    },
    {
      "id": "ditch_warden_3",
      "job": ["Station warden"],
      "mood": ["short"],
      "text": "No crossing the rails to reach the other platform — climb back up to the street like everybody else."
    },
    {
      "id": "ditch_warden_4",
      "job": ["Station warden"],
      "saw": "crime",
      "text": "Ticket hall cameras link straight to Police Headquarters two blocks north! Stand clear of the fare gates!"
    },
    {
      "id": "ditch_kiosk_1",
      "job": ["Station kiosk vendor"],
      "hours": [6, 12],
      "text": "Tea's hot, papers are dry, and the train to College Hill's due in four minutes."
    },
    {
      "id": "ditch_kiosk_2",
      "job": ["Station kiosk vendor"],
      "weather": ["rain", "storm"],
      "text": "Whenever it pours in the Plat, I sell out of cheap umbrellas before nine and nobody leaves the canopy."
    },
    {
      "id": "ditch_kiosk_3",
      "job": ["Station kiosk vendor"],
      "mood": ["warm"],
      "text": "Best spot in Port Accord in January — seven metres under the frost and the tile stays the same temperature all year."
    },
    {
      "id": "ditch_kiosk_4",
      "job": ["Station kiosk vendor"],
      "mood": ["short"],
      "text": "I sell coffee and transit cards, not directions to Megacorp's private line. That's over under their own tower."
    },
    {
      "id": "ditch_clean_1",
      "job": ["Night track cleaner"],
      "hours": [22, 6],
      "text": "Forty steps down on each side, and every crisp packet in the Plat blows straight down the open stair well."
    },
    {
      "id": "ditch_clean_2",
      "job": ["Night track cleaner"],
      "text": "Used to be a tunnel under the rails between the two ticket halls, back on the old drawings. Sealed off — saved nobody five paces anyway."
    },
    {
      "id": "ditch_clean_3",
      "job": ["Night track cleaner"],
      "mood": ["warm"],
      "text": "Quiet down here at two in the morning. Just the lift humming in its shaft and the sump pumps ticking behind the tiles."
    },
    {
      "id": "ditch_clean_4",
      "job": ["Night track cleaner"],
      "mood": ["short"],
      "text": "Watch the wet flags by the fare gates — I only just mopped off the mud from the Yards train."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **SOUTH DITCH** (displayed on the lit `SignRight` and `SignLeft` steel entrance gantries over the top of both pavement stair wells at `y = 7.4 m`, paired with the **Ditch teal roundel** post beside each mouth, repeated on the glass lift fascia and on the dark departure boards inside the hall).
- **Colours (hex)** (strictly matching `art/metro_station.py` & `station_under.tscn` `glow.gd`):
  - Ditch line roundel & tile wall stripe: `#2f6f6a` (Port Accord Ditch teal)
  - Crossing line accent (on network map): `#c0503a` (terracotta)
  - Platform safety edge & stair nosings: `#d9b23a` / `#c9a634` (safety ochre-yellow)
  - Cream station tiles & map backing: `#d8d3c4` / `#efece2`
  - Ticket machines & dark steel trim: `#3b4752` / `#4c5156` with `#3fd07a` green tap readers
  - Warm-white ceiling panels (`light`): `#f3efe0` (`Color(1, 0.96, 0.86, 1)`)
- **Lettering**: clean municipal sans-serif white capitals on deep Ditch-teal `#2f6f6a` backlit enamel bars, flanked by the square-barred circular transit roundel so pedestrians spot both pavement drops from a block away down the Plat.

---

## What a player will try (the What If rule)

1. **Riding a motorbike or skateboard straight down the 40-step concrete stair (`Stair`, `3.0 m` wide with a smooth continuous solid ramp collider beneath the treads!), through the `1.4 m` ticket-hall doorway, and vaulting the five `1.0 m` fare gates onto the platform**: Because `station_stair.glb` uses a single smooth solid ramp slab under its drawn steps, a motorbike or skateboard blasts smoothly all the way down `6.4 m` into the right ticket hall, skids past the six blue-grey ticket machines and terracotta kiosk, and threads straight through the `1.0 m` fare-gate lanes onto the `68 m` platform — letting you race right alongside an arriving metro train or drop down the `4 m` end ramp directly into the dark railway tunnel!
2. **Jumping down onto the twin tracks (`1.0 m` drop) to cross between `PlatformRight` and `PlatformLeft` — or running into the dark `+Z` / `-Z` tunnel mouths to lose a helicopter and police chase**: Dropping off the yellow `#d9b23a` edge lets you sprint across the ballast and sleepers or run straight down the `4 m` concrete end ramps into the `8.4 × 4.5 m` concrete tunnel box — completely hiding you from aerial helicopters (`Rooms` occluder seals the station from the street above!) — at the constant peril of an oncoming driverless MRMC train filling the entire tunnel bore at speed.
3. **Trapping pursuers or setting off a fight inside the `2.4 × 2.6 m` glass passenger lift (`Lift`)**: Stepping into `station_lift_car` just before `station_lift_door` closes seals you behind solid sliding glass while officers hammer on the outside glass box (`LiftShaft`), buying a full `6.4 m` vertical escape straight up onto the Plat pavement (or straight back down into the ticket hall) as `core/blocks/lift.gd` cycles smoothly between landings.

Next: staging/gemini/sheet_walabys_store.md.
