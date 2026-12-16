# Port Accord Airport Hangars (`base:hangars`)

## Chosen

- **Block**: `mods/base/blocks/hangars.json` (`base:hangars`, `"Hangars"`, `"compound": "airport"`). Sits inside the airport perimeter next to `base:air_terminal` and `base:apron`: twin **`36 × 11 × 36 m`** walk-in steel maintenance hangars (`hangar_w` at `[-23, 0, 2]` and `hangar_e` at `[23, 0, 2]`), each opening south onto the apron through a giant **`28 × 8 m`** bay doorway and north onto the staff road through a `1.5 × 2.3 m` crew door. Each hangar holds a `3.4 m`-tall corner toolroom partition plus four crates, four shelf racks, two worktables, a chair, two steel lockers, two oil barrels, and a spare aircraft tyre. Flanking the north side are twin dispatch offices (`office_w` and `office_e`), twin `4.5 m` aviation fuel tanks (`tank_a` and `tank_b`) inside a concrete `bund`, and fourteen staff bays with five awake vehicles; airside sit a service `van`, a yellow `pickup`, and **three awake flyable `base:plane` aircraft** (cream inside `hangar_w`, yellow inside `hangar_e`, and blue-grey parked out on the south apron).
- **Name**: **Port Accord Airfield — Hangars 1 & 2** (West Hangar for charter/freight engineering, East Hangar for flight-club and light-twin servicing).
- **Jobs**: `mods/base/people/jobs.json` already assigns **Baggage handler** (`[5, 14]`) and **Aircraft fitter** (`[7, 16]`) to `base:hangars`. Both are kept verbatim, with an optional **Apron refueller** (`[6, 15]`) suggested for the north fuel `bund` and bowser runs.
- **No currency units**: Landing fees, hangar rent, and fuel surcharges use relative phrasing only.

---

## Why it is here (Star Trek V)

Port Accord's airport terminal (`base:air_terminal`) handles the short-hop passenger crowd, but an airfield only stays open if somebody keeps the props, undercarriages, and freight twins flying in coastal crosswinds. The twin 36-metre steel sheds sit one taxiway down from the terminal, tucked behind the perimeter road so delivery lorries can reach `office_w` and `office_e` on the landside while aircraft roll straight out of the 28-metre south bays onto the apron.

Hangar 1 (west, housing the cream aircraft) works coastal mail runs, survey charters, and Merrocks executive hops; Hangar 2 (east, housing the yellow aircraft and with the blue-grey spare parked outside) handles private light aircraft, flight-school maintenance, and spare-parts teardown. Between them sits the concrete fuel `bund` with `tank_a` and `tank_b` — high enough to keep spills out of the airfield drains, close enough to top off a wing tank before the morning fog lifts off the Ditch.

---

## Who works here

Exact `mods/base/people/jobs.json` schema. The first two rows are canonical in `jobs.json`; the third is an optional addition for the fuel bund and apron marshalling:

```json
[
  { "name": "Baggage handler", "at": ["base:apron", "base:air_terminal", "base:hangars"], "share": 2, "hours": [5, 14] },
  { "name": "Aircraft fitter", "at": ["base:hangars"], "share": 1, "hours": [7, 16] },
  { "name": "Apron refueller", "at": ["base:hangars", "base:apron"], "share": 1, "hours": [6, 15] }
]
```

- **Baggage handler** (`05:00–14:00`): Shuttles freight `crate`s and spare cartons between the terminal apron, the airside service `van` and yellow `pickup`, and the north loading bays behind `hangar_w` and `hangar_e`.
- **Aircraft fitter** (`07:00–16:00`): Works inside both 36-metre steel bays — checking magnetos and landing-gear tyres, logging parts off the four `shelf` racks and two `table`s in each corner toolroom, signing off pre-flight release slips on a ruggedised tablet.
- **Apron refueller** (`06:00–15:00`): Monitors gauges on `tank_a` and `tank_b` inside the concrete `bund`, grounds hoses before fuelling the cream, yellow, and blue-grey aircraft, and keeps unauthorised cars off the south taxi apron.

---

## Who lives here

Nobody lives inside the airport compound. `base:hangars` is not listed in `mods/base/people/homes.json` (`0` residents). Staff drive in and use the fourteen north parking bays before dawn.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live entities inside `mods/base/blocks/hangars.json`:

1. **The three flyable aircraft (`base:plane` × 3 — enter/taxi/fly)**
   - **What they are**: The cream plane parked inside `hangar_w` (`[-23, 0.3, 6]`), the yellow plane inside `hangar_e` (`[17, 0.3, 4]`), and the blue-grey plane sitting already outside on the south apron (`[33, 0.3, 31]`).
   - **Use**: Climb into the cockpit, fire the prop, taxi straight out of the `28 × 8 m` south hangar bay onto the apron, and lift off over Port Accord — or taxi one hangar's plane across the apron into the other hangar.
   - **Before You, After You**: Fitters leave the apron aircraft pre-flighted for morning charters and keep the hangar machines rolling in and out on maintenance checks. If the player steals the cream plane out of Hangar 1 and clips a crate on the way out, the fitters stare up into the sky, log an unauthorised departure on the airside radio, and shove the scattered gear clear of the bay line.

2. **The airside yellow pickup and service van (`base:pickup`, `base:van` — enter/drive)**
   - **What they are**: The yellow follow-me `pickup` and white service `van` parked airside between the hangars and the apron, alongside five more awake staff vehicles in the fourteen north landside bays.
   - **Use**: Tear up and down the taxiway without drawing a street traffic jam, haul medium props (`crate`, `tire`, `barrel`) out of the toolrooms, or race a taking-off plane down the apron edge.
   - **Before You, After You**: Baggage handlers and fitters run the yellow pickup between Hangar 2, the fuel bund, and `base:air_terminal`. Leave it parked sideways inside Hangar 1's bay door and ground crew have to steer round it when towing the next airframe in.

3. **The toolroom crates, barrels, and aircraft tyres (`base:crate` × 8, `base:barrel` × 4, `base:tire` × 2, medium — carry/roll/stack)**
   - **What they are**: Spare-parts crates, aviation-oil drums, and heavy rubber tyres stocked in both hangars' `3.4 m`-partitioned corner toolrooms.
   - **Use**: Stack crates against the `3.4 m` interior toolroom partition to climb up onto the toolroom top for a sniper's-eye view of the whole 36-metre bay, or roll tyres and oil drums out across the south bay mouth as an obstacle course for taxiing planes.
   - **Before You, After You**: Fitters keep fresh oil drums topped up and spare tyres racked beside the shelves. Scatter them across the hangar floor and the morning crew spends half an hour dragging everything back behind the yellow bay line before the chief fitter arrives.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, grounded in Port Accord's airfield and the One Note Different rule (2030 aviation routines: automated transponder gate checks, drone-corridor NOTAMs over the Plat, digital logbook sign-offs, biometric airside badges):

```json
{
  "about": "Lines for staff at Port Accord Airport Hangars (base:hangars).",
  "lines": [
    {
      "id": "hangars_handler_01",
      "job": "Baggage handler",
      "text": "Early mail bags go through Hangar One before six; if the fog sits on the Ditch we just stack the crates by the toolroom and wait."
    },
    {
      "id": "hangars_handler_02",
      "job": "Baggage handler",
      "text": "Somebody took the yellow pickup out past the fuel bund again and left two mud stripes right across the apron markings."
    },
    {
      "id": "hangars_handler_03",
      "job": "Baggage handler",
      "text": "Airside badge reader on the north crew door hates wet gloves — half the morning shift just knocks on the glass till a fitter opens it."
    },
    {
      "id": "hangars_handler_04",
      "job": "Baggage handler",
      "text": "Freight pallets weigh twice what they did ten years ago, all battery packs and spare sensor pods for the coastal towers."
    },
    {
      "id": "hangars_fitter_01",
      "job": "Aircraft fitter",
      "text": "Yellow bird in Hangar Two is signed off for circuits; cream one in Hangar One still needs its port brake checked before anybody touches the throttle."
    },
    {
      "id": "hangars_fitter_02",
      "job": "Aircraft fitter",
      "text": "Airspace notice says delivery drones hold under four hundred feet over the Plat, which still leaves them right where a careless student turns final."
    },
    {
      "id": "hangars_fitter_03",
      "job": "Aircraft fitter",
      "text": "The logbook's all tablet sign-off now, won't let you close a job until you scan every spanner back into the toolroom locker."
    },
    {
      "id": "hangars_fitter_04",
      "job": "Aircraft fitter",
      "text": "Hangar rent costs three times what a warehouse bay in the Yards does, and the north roof still drips straight onto my worktable."
    },
    {
      "id": "hangars_refueller_01",
      "job": "Apron refueller",
      "text": "Tank A is avgas, Tank B is jet fuel — mix those hoses once and you won't be working anywhere near Port Accord again."
    },
    {
      "id": "hangars_refueller_02",
      "job": "Apron refueller",
      "text": "Keep cigarettes and hot exhausts well clear of the concrete bund; the vapour sensors scream straight to the fire station."
    },
    {
      "id": "hangars_refueller_03",
      "job": "Apron refueller",
      "text": "Blue-grey machine out on the south apron's topped off and chocked — pilot said he was only going to the terminal for coffee an hour ago."
    },
    {
      "id": "hangars_refueller_04",
      "job": "Apron refueller",
      "text": "Automatic transponder gate flags every prop that rolls out of the bay without a flight plan, though it can't physically grab the tail."
    }
  ]
}
```

---

## Its sign

- **South hangar fascias (above the `28 × 8 m` open bays)**: Large riveted steel panels spanning the upper lintel of each shed — slate-grey field `#56616b`, crisp off-white painted block numerals **`HANGAR 1 · MAINTENANCE & CHARTER`** on `hangar_w` and **`HANGAR 2 · LIGHT AVIATION`** on `hangar_e`, accented with a high-visibility safety-yellow hazard stripe `#d8b236` along the bay head.
- **North landside crew doors & fuel bund**: White enamel warning plates `#e6e3d8` with dark navy `#1f2d3d` sans-serif capitals (**`PORT ACCORD AIRFIELD · AIRSIDE ACCESS · PASSES MUST BE SHOWN`**) and a red-bordered plate `#b53830` on the concrete bund (**`AVIATION FUEL · NO SMOKING · NO UNAUTHORISED VEHICLES`**).

---

## What a player will try (the What If rule)

1. **Steal the cream plane directly from inside `hangar_w`, open full throttle before clearing the `28 × 8 m` doorway, and try to lift off straight across the apron.**
   - *What happens*: The `28 m` bay width gives just enough wing clearance if lined up dead centre, so a steady pilot can taxi straight out and climb over the terminal; skew three metres sideways and a wingtip clips the steel jamb or sends the corner toolroom's crates and barrels tumbling across the floor while the fitter dives behind the lockers.

2. **Park all five north-lot cars and both airside service vehicles inside `hangar_e` alongside the yellow plane to turn it into a private chop-shop garage.**
   - *What happens*: Because both hangars are `36 × 36 m` clear-span walk-in interiors with 28-metre doors, all seven wheeled vehicles fit easily beside the yellow aircraft with room to spare — turning Hangar 2 into an improvised indoor motor show and stunt arena completely sheltered from street sightlines.

3. **Drive the yellow `pickup` at top speed into the concrete fuel `bund` (`tank_a` and `tank_b`) or try to fly the blue-grey apron plane straight through one hangar and out the other.**
   - *What happens*: The concrete `bund` wall catches low bumpers hard enough to launch or wedge the pickup nose-up against the `4.5 m` tanks while staff scatter; meanwhile, trying to thread a `base:plane` sideways between the twin hangars turns into an unforgettable wing-clipping comedy right in front of the airport perimeter.

Next: staging/gemini/sheet_offices.md.
