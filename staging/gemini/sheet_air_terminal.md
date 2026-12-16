# Building Sheet: `air_terminal` (Port Accord Airport Terminal)

## Chosen
- **Block**: `base:air_terminal` (`mods/base/blocks/air_terminal.json`, title `"Airport Terminal"`, `compound: "airport"`).
- **Structures & exact layout** (read directly from `mods/base/blocks/air_terminal.json`):
  - **`hall`** (`pos [0, 0, 5]`, `76 × 9 × 30 m` glass-and-concrete curtain-wall terminal, `enterable: true`, `#b9b4a6` terrazzo floor):
    - **Landside (north)**: `62 m` cantilevered pale-steel `porch` (`y = 4.6 m`, four columns), `26 × 1.8 m` navy `#2f4f6b` rooftop `name_board` (`y = 9.0`), three `9 m` flagpoles (`#c94a3a`, `#2f4f6b`, `#d9b23a`), **two `4.0 × 2.8 m` open north entrances** (`x = ±12`) framed by `12–14 m` breakable `glass_pane` walls, yellow kerb crossings, `bench` × 2, `trash_can` × 2, and three awake drop-off vehicles (navy `sedan`, ochre `sedan`, yellow shuttle `van`).
    - **Main concourse**: **eight check-in `counter`s** (`x = -29..-17` and `+17..+29`), central **concourse newsstand/kiosk** (three `shelf` racks + central `counter` at `x = 0`), and **24 back-to-back metal waiting `seats`** facing the huge `30 m` south airside viewing glass.
    - **West partitioned wing (`x < -32.5`)**: two rooms behind `1.6 m` doors holding an administration office (`desk`, `chair`, `cabinet` × 2, `sofa`) and flight-crew briefing lounge (`table`, four `chair`s, `desk`, `cabinet`).
    - **East partitioned wing (`x > +32.5`)**: ground-crew locker & baggage rooms (`locker` × 2, `barrel`, `shelf`, stacked luggage `crate` × 3 behind a `2.4 m` baggage door).
    - **Airside (south, `z >= 20`)**: **two open `3.0 × 2.6 m` boarding gate doors** (`x = ±20`) opening directly onto yellow-striped aircraft stands (`cone` × 4, luggage `crate` × 3, white ground-ops `base:pickup` at `[2, 0.35, 30]`), flanked by `2.6 m` security fences (`air_fence_w`/`e`) and the **`31.1 m`-tall Air Traffic Control Tower** (`tower_shaft`, `#2f4a5a` `tower_cab`, `tower_roof`, `5 m` red `tower_mast` at `[34, 0, 34]`).
- **Jobs**: keeps the canonical `Baggage handler` row verbatim from `mods/base/people/jobs.json` line 35 and adds `Check-in clerk` and `Air traffic controller` for the eight desks and `31 m` tower.
- **Currency**: omitted / relative only; no real-world airlines, brands, or people.

---

## Why it is here (Star Trek V)

Port Accord's municipal airfield grew out of a post-war mail strip into a regional jet terminal once Megacorp's pharmaceutical and robotics divisions started flying executives, parts, and clinical shipments in and out every morning. In 2030 the `76 m` terminal runs lean and unsentimental: two north drop-off doors, eight check-in desks, a central newsstand selling overpriced neck pillows and travel adaptors, and two wide open south boarding gates (`x = ±20`) walking passengers straight across the concrete apron to commuter props and regional jets under the eye of the `31 m` control tower. Half the traffic is Wendwater and Megacorp business flyers; the other half is charter tourists heading for the coast who park in `air_carpark` and groan at the yellow shuttle van.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (first row verbatim from `mods/base/people/jobs.json` line 35):

```json
[
  { "name": "Baggage handler", "at": ["base:apron", "base:air_terminal", "base:hangars"], "share": 2, "hours": [5, 14] },
  { "name": "Check-in clerk", "at": ["base:air_terminal"], "share": 3, "hours": [5.5, 20.5] },
  { "name": "Air traffic controller", "at": ["base:air_terminal"], "share": 1, "hours": [6, 22] }
]
```

*(Baggage handlers start at `05:00` moving `crate`s between the east baggage room (`x > 32.5`) and the yellow apron stands beside the white ground-ops `pickup`; check-in clerks staff the eight `counter`s and central kiosk from the first regional departure to the last evening arrival; the controller works shifts in the `22 m`-high `#2f4a5a` cab of `tower_shaft` and grabs coffee in the west crew lounge (`table`, `sofa`) between traffic peaks.)*

---

## Who lives here

Nobody lives in `base:air_terminal` (not listed in `mods/base/people/homes.json`), though stranded red-eye flyers regularly doze across the 24 back-to-back metal waiting `seats` overlooking the dark runway apron until the `05:30` check-in desks open.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The 24 back-to-back gate waiting `seats` & central newsstand (`shelf` × 3, `counter`)**
   - **Where**: spanning the main `76 × 30 m` concourse — six double-sided banks of metal `seats` (`z = 5.6 / 6.25` local, `metal`, seats at `0.45 m`) looking directly through the `30 m` south glass wall onto the aircraft apron, backed by the central kiosk (`x = 0, z = -7.5`).
   - **When used**: sit (`[E] Sit`) at the departure gates watching jets taxi past `tower_shaft` or pick up bottled water, magazines, and airport snacks from the central kiosk counter (twice what they cost in town, naturally).
   - **Before You, After You**: before you walk through the north `4 m` doors, four travellers in coats sit spaced along the east gate benches checking phones while a clerk behind counter 2 tags a suitcase; after you stand up, a boarding call pulls half the benches toward the south `x = +20` gate door.

2. **The west flight-crew lounge (`sofa`, `table`, `desk` × 2) & east baggage store (`crate` × 3, `locker` × 2)**
   - **Where**: behind the `4.0 m`-high interior partitions at the west (`x < -32.5`) and east (`x > +32.5`) ends of `hall`, entered through open `1.6 m` / `2.4 m` doorways.
   - **When used**: sit on the crew-lounge `sofa` (`seats` at `0.42 m`) out of sight of the main concourse, read flight schedules clipped to the west office `desk`s, or slip through the `2.4 m` east baggage doorway past `locker` × 2 and stacked `crate`s (`armful` 20 kg) to bypass the crowded check-in counters straight toward the south apron.
   - **Before You, After You**: before you open the west wing doorway, an off-duty pilot sits at the four-chair `table` pouring coffee while a baggage handler hauls a `crate` out of the east storeroom toward `[-24, 23]` on the apron; after you leave, the handler locks his spare jacket into one of the east steel `locker`s.

3. **The airside ground-ops pickup (`base:pickup` at `[2, 0.35, 30]`) & landside shuttle van (`base:van` at `[4, 0.35, -19.5]`)**
   - **Where**: the white `#d8d8d0` airport utility `pickup` parked awake right between the two yellow aircraft stands on the south apron, and the yellow `#d9b23a` terminal shuttle `van` parked outside the north drop-off canopy (`porch`).
   - **When used**: climb into the white apron `pickup` (`enter` verb) to race across the `apron`, `taxiway`, and `runway` blocks toward parked aircraft and `hangars` — or grab the yellow shuttle `van` outside the north kerb to blend straight back onto Port Accord's ring road.
   - **Before You, After You**: before you step out the south `x = -20` gate, a baggage handler checks the four orange runway `cone`s (`z = 33`) beside the white pickup; after you walk back landside, a taxi driver leans against the ochre `#8f7a2f` sedan outside `porch` waiting for the next arrival.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "air_bag_1",
      "job": ["Baggage handler"],
      "hours": [5, 14],
      "text": "Mind the yellow apron lines — jet blast off stand two will blow a twenty-kilo crate straight into the fence."
    },
    {
      "id": "air_bag_2",
      "job": ["Baggage handler"],
      "text": "Half our cargo runs are chilled Wendwater vials heading out on the six-thirty prop. Don't drop those boxes."
    },
    {
      "id": "air_bag_3",
      "job": ["Baggage handler"],
      "mood": ["short"],
      "text": "White pickup's for runway marshals, not joyriders. Get back behind the glass."
    },
    {
      "id": "air_bag_4",
      "job": ["Baggage handler"],
      "mood": ["warm"],
      "text": "Best sunrise in Port Accord is out by the west cones watching the fog lift off the runway."
    },
    {
      "id": "air_clerk_1",
      "job": ["Check-in clerk"],
      "text": "Eight desks, two boarding gates, and people still sprint to the wrong end of the hall with five minutes to spare."
    },
    {
      "id": "air_clerk_2",
      "job": ["Check-in clerk"],
      "weather": ["rain", "storm"],
      "text": "Crosswind off the Wend holds every light plane on the apron — kiosk sells out of coffee before ten on days like this."
    },
    {
      "id": "air_clerk_3",
      "job": ["Check-in clerk"],
      "mood": ["warm"],
      "text": "Shuttle van outside the north canopy runs straight to the Circle every twenty minutes when the Spine isn't jammed."
    },
    {
      "id": "air_clerk_4",
      "job": ["Check-in clerk"],
      "saw": "crime",
      "text": "Airport security! Somebody just forced the south gate onto the active apron!"
    },
    {
      "id": "air_atc_1",
      "job": ["Air traffic controller"],
      "text": "Twenty-two metres up in that blue glass cab you can watch every chopper in the AC try to land on Megacorp's crown."
    },
    {
      "id": "air_atc_2",
      "job": ["Air traffic controller"],
      "mood": ["short"],
      "text": "If you take a plane off that runway without clearance, don't expect the tower to keep the lights on for you."
    },
    {
      "id": "air_atc_3",
      "job": ["Air traffic controller"],
      "hours": [6, 15],
      "text": "Morning wave's all Megacorp charters and freight; afternoons are quiet enough to finish a crossword."
    },
    {
      "id": "air_atc_4",
      "job": ["Air traffic controller"],
      "mood": ["warm"],
      "text": "Crew lounge on the west side has the only decent sofa in the terminal — just don't tell the airport manager."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **PORT ACCORD AIRPORT** (bold white sans-serif capitals mounted across the `26.0 × 1.8 m` navy `#2f4f6b` rooftop `name_board` at `y = 9.0 m` directly above the `62 m` cantilevered north drop-off canopy, flanked to the west by three `9 m` ceremonial flagpoles flying crimson, navy, and gold flags).
- **Colours (hex)** (strictly matching `mods/base/blocks/air_terminal.json`):
  - Rooftop fascia & middle flag: `#2f4f6b` (civic aviation navy)
  - Lettering & canopy steel: `#d8d8d0` / `#c8ccd0` (bright silver-white)
  - Control tower glazing & beacon mast: `#2f4a5a` tinted tower glass topped by `#c94a3a` aviation red
  - Apron stand markings & kerb crossings: `#d9b23a` / `#c9b037` (airfield yellow)
- **Lettering**: crisp wide-tracked modern aviation sans-serif capitals in luminous off-white across the `26 m` navy signboard so approaching shuttles and taxis read the terminal clearly from `air_carpark`.

---

## What a player will try (the What If rule)

1. **Driving the yellow shuttle `base:van` or a stolen car straight through the `4.0 × 2.8 m` open north entrance (`x = ±12`), blasting across the entire `76 m` terrazzo concourse through all 24 metal waiting `seats`, and bursting right out through the `30 m` south airside `glass_pane` curtain wall onto the active runway apron!**: Every north door is `4.0 m` wide (zero bollards!) and the south viewing wall is `30 m` of breakable `glass_pane` (`glass` kind: `shatter`, `car: goes_through`), so a player can literally drive straight *through* the airport terminal from the street drop-off onto the runway — scattering check-in `counter`s, `seats`, and luggage `crate`s while triggering an immediate airfield-wide police response.
2. **Sprinting straight out either open `3.0 × 2.6 m` south boarding gate (`x = ±20`), grabbing the white ground-ops `base:pickup`, and racing onto the runway to hijack a parked aircraft**: Because `air_terminal` links seamlessly onto `apron`, `taxiway`, and `runway` with no loading screen, cutting through the concourse (or right through the `2.4 m` east baggage room) puts you directly on the tarmac in seconds — turning a street chase into an airborne escape!
3. **Landing a helicopter on the flat `76 × 30 m` terminal roof (`y = 9.0 m`) right behind the `26 m` navy `name_board`, or perching beside the `25.6 m` `tower_roof`**: The broad flat roof of `hall` makes an ideal elevated helicopter staging pad overlooking the entire airport compound (`air_carpark` to the north, `apron` and `runway` to the south) completely out of reach of ground patrol cars.

Next: staging/gemini/sheet_block_one.md.
