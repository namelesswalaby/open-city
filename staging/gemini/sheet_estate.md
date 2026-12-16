# Port Accord Municipal Estate (`base:estate`)

## Chosen

- **Block**: `mods/base/blocks/estate.json` (`base:estate`, `"Estate"`). It is one of Port Accord's reusable housing-estate blocks — three pre-cast concrete slab blocks (`slab_north` 38 × 22 × 12 m, `slab_east` 12 × 28 × 36 m, `slab_west` 11 × 16 × 20 m) framing a grassed courtyard, a primary-coloured playground, a brick bin store, an eleven-bay south-east car park, and a single-storey walk-in **`lobby`** (9 × 3.4 × 7 m) linking the courtyard to `slab_east`.
- **Naming and tone**: Built by Port Accord Council in the post-war clearance boom to rehouse families from the crowded back-to-backs near the Yards and Lowside, and now run as mixed council and leasehold flats. Because `base:estate` repeats across outer residential districts, the sheet treats the block as a municipal estate type (**Port Accord Council Housing — Estate Block**) with one representative block board (**Alder Court · Blocks A–C**).
- **Jobs**: `mods/base/people/jobs.json` already assigns **Caretaker** (`"hours": [7, 15]`) to `base:estate`. This sheet keeps that job verbatim and adds one night/evening presence — **Housing Warden** (`[15, 23]`) — as a suggested companion for late-shift coverage, while keeping the canonical `homes.json` count of **22** residents.
- **No currency units**: Rents, service charges, and deposits are discussed without naming pounds, pence, or dollars.

---

## Why it is here (Star Trek V)

Port Accord grew faster than its terrace rows could hold once the Yards, the dock berths, and the Wendbank works expanded. The council cleared low-lying plots on the Plat's fringes and threw up three-slab prefab estates: one long north slab to break the wind off the Collar, one tall east tower (`slab_east`, 28 m) to pack the numbers in, and a shorter west slab (`slab_west`, 16 m) to leave afternoon light on the playground in the middle.

Between the east tower and the courtyard sits the walk-in **lobby** (`9 × 3.4 × 7 m`) — once a staffed concierge room and pram store, now a battered entrance lounge with a saggy sofa against the glass, two steel caretaker lockers, and a parcel-drop board bolted to the plaster in the late 2020s so couriers stop leaving boxes in the rain. Outside, the estate is self-contained on paper: eleven painted bays for residents' sedans and trade vans, a walled bin store with a steel dumpster, a swings-and-slide playground with a loose football, two benches where retired tenants watch the bus shelter, and a red post box on the kerb. Everybody who lives here walks past everybody else's washing, bins, and parked cars twice a day, which makes the courtyard the noisest rumour mill in the ward.

---

## Who works here

Exact `mods/base/people/jobs.json` schema. The first row is already canonical in `jobs.json`; the second is an optional addition for afternoon/evening coverage across the city's estates and towers:

```json
[
  { "name": "Caretaker", "at": ["base:school", "base:towers", "base:estate"], "share": 1, "hours": [7, 15] },
  { "name": "Estate warden", "at": ["base:estate", "base:towers"], "share": 1, "hours": [15, 23] }
]
```

- **Caretaker** (`07:00–15:00`): Opens the bin store for the collection lorry, sweeps the lobby, resets the door closer tenants keep wedging with a half-brick, fishes footballs off the flat lobby roof, and logs broken landing lights into a council tablet that takes three weeks to raise a job ticket.
- **Estate warden** (`15:00–23:00`): Patrols the courtyard after school lets out, checks the car park for non-resident vans blocking the eleven bays, resets the communal parcel-locker touchscreen when rain gets behind the bezel, and locks the side gate at dusk.

---

## Who lives here

Exact `mods/base/people/homes.json` schema (already canonical):

```json
{
  "base:estate": 22
}
```

Twenty-two residents live across the three slabs — dockers and lorry drivers on early shifts out of the Yards, hospital porters and Mega Mart late-till workers coming back past midnight, school kids crossing the playground at 08:30, and retired tenants who have lived in Block B since the panels were still pale grey and sit on the courtyard benches from ten till four.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and seats, and matching the live props inside `mods/base/blocks/estate.json`:

1. **The lobby sofa (`base:sofa`, heavy — push/drag, 2–3 seats)**
   - **What it is**: The worn communal sofa sitting inside the `9 × 3.4 × 7 m` walk-in lobby beside the south `glass_pane` window.
   - **Use**: Sit to wait out rain or watch the courtyard through the glass, or shove it across the `2.4 × 2.4 m` west doorway to prop the lobby open (or wedge a vehicle chase off the footpath).
   - **Before You, After You**: Before the player arrives, tenants drop shopping bags on it while checking their post and retired residents rest there when the bus is late. If the player drags it out onto the courtyard grass or turns it sideways in the doorway, the caretaker grumbles about "fly-tipping inside the foyer" and pushes it back against the south glass on the morning shift.

2. **The playground ball (`base:ball`, light — pick up, throw, kick)**
   - **What it is**: The loose ball sitting in the middle of the playground beside the red swing frame (`swing_a`/`b`/`bar`), blue `slide`, and yellow climbing `frame`.
   - **Use**: Kick across the courtyard, bounce off the pre-cast concrete panels of `slab_west`, lob over the lobby roof, or boot into the `4.5 × 1.6 m` lobby window.
   - **Before You, After You**: Kids kick it around after 16:00 and leave it wherever they get called in for tea. If the player boots it into the street or down into the bin store, the next day a new scuffed ball (or the same one fished out by the caretaker) is back by the slide.

3. **The caretakers' steel lockers (`base:locker` × 2, heavy — open/stash/push)**
   - **What they are**: Two upright steel lockers inside the lobby holding spare keys, salt bags, fuse wire, and unclaimed parcels too big for the flats' letterboxes.
   - **Use**: Open to inspect or stash light carried items out of sight of the street, or tip/shove as makeshift cover if trouble spills off the kerb into the foyer.
   - **Before You, After You**: The caretaker leaves a clip-on work order and a bag of grit in the left locker for frost mornings. If the player dumps something absurd inside (a traffic cone, a stolen briefcase, a playground ball), the evening warden tags it as lost property on the noticeboard.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, grounded in Port Accord life and the One Note Different rule (routine 2030 council-estate details: smart parcel lockers, automated damp-sensor pings, camera-grid parking notices, AI housing-repair queues):

```json
{
  "about": "Lines for staff at Port Accord housing estates (base:estate).",
  "lines": [
    {
      "id": "estate_caretaker_01",
      "job": "Caretaker",
      "text": "Somebody wedged the lobby door with a half-brick again; the fob reader's been beeping at thin air since six."
    },
    {
      "id": "estate_caretaker_02",
      "job": "Caretaker",
      "text": "Every flat's got a damp sensor pinging the council dashboard now, and they still send me up with one tin of anti-mould paint."
    },
    {
      "id": "estate_caretaker_03",
      "job": "Caretaker",
      "text": "If a football lands on the lobby roof I fetch it down on Fridays; I'm not fetching the ladder out four times a day."
    },
    {
      "id": "estate_caretaker_04",
      "job": "Caretaker",
      "text": "Tenants used to wait for the postman; now half the courtyard's queued by the parcel locker arguing with a screen."
    },
    {
      "id": "estate_warden_01",
      "job": "Estate warden",
      "text": "Eleven bays for three slab blocks, and two of them are full of vans whose owners haven't lived in Eastfield since last winter."
    },
    {
      "id": "estate_warden_02",
      "job": "Estate warden",
      "text": "The camera pole on the corner reads plates for the council fine bot, so half the lads park sideways behind the bin store instead."
    },
    {
      "id": "estate_warden_03",
      "job": "Estate warden",
      "text": "Playground stays lit till nine; after that it's just teenagers sitting on the slide pretending they didn't hear me."
    },
    {
      "id": "estate_warden_04",
      "job": "Estate warden",
      "text": "Log a broken lift in the housing app and the bot asks if you've tried using the stairs — try telling fourth-floor Block B that."
    }
  ]
}
```

---

## Its sign

- **Board**: Painted council estate directory board mounted beside the lobby entrance and at the south-east car park approach, aluminium sheet on two dark-grey steel posts.
- **Colours**: Municipal slate-blue header `#2f4558`, cream directory field `#d8d4c8`, dark charcoal lettering `#1f2226`, muted red warning band `#9b3a32` at the base (`NO BALL GAMES ON CAR PARK · RESIDENTS' PERMITS ONLY`).
- **Lettering**: Plain sans-serif civic capitals — **`PORT ACCORD COUNCIL · ESTATE HOUSING`** on the top band, block arrows (**`BLOCK A (NORTH) · BLOCK B (EAST) · BLOCK C (WEST)`**) below, and a weathered sticker in the lower corner pointing to the lobby parcel lockers.

---

## What a player will try (the What If rule)

1. **Drive one of the five parked estate vehicles straight through the playground and into the lobby doorway.**
   - *What happens*: The `2.4 × 2.4 m` west lobby opening is just wide enough to wedge a `base:sedan` bonnet halfway inside while scraping both jambs, and the red swing frame and blue slide sit straight across the courtyard shortcut. Residents scatter off the benches, the ball ricochets across the concrete, and smashing the south `glass_pane` (`4.5 × 1.6 m`) turns the lobby into a drive-through shortcut with the sofa pinned against the lockers.

2. **Stack the courtyard benches, trash can, and lobby sofa to climb onto the `3.4 m` flat lobby roof (or the `bin_store` roof).**
   - *What happens*: Because the lobby is `3.4 m` high and sits flush against `slab_east`, dragging the heavy sofa and courtyard benches against the wall gives a nimble player a genuine makeshift stair onto the lobby roof — a quiet vantage point over the playground, the eleven parking bays, and the kerbside bus shelter.

3. **Steal every parked car out of the eleven-bay lot and barricade the single entrance with the `dumpster` from the bin store.**
   - *What happens*: Shoving the dumpster out of `[3, 13]` into the car park mouth blocks the whole SE lot; drivers returning from late shifts circle the block honking, the warden logs an obstruction, and the courtyard instantly turns into a locked-down stunt arena for the remaining van.

Next: staging/gemini/sheet_filling_station.md.
