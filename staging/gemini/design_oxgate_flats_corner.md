# Design: Oxgate Bottom Road Grocery & Laundromat (`oxgate_flats_corner`)

## Chosen

- **Town**: Oxgate (`docs/towns/oxgate.md`, Detail Drawing 3 — the River Flats), sited on a corner lot fronting **Bottom Road** (`row_6_1`) between the 414 shotgun houses and gable cottages south of the Beepis glass works.
- **Building**: **`oxgate_flats_corner`** — **Bottom Road Market & Flats Wash**, a `12.0 × 10.0 m` single-storey Midwest brick-and-concrete-block corner commercial building housing a neighbourhood grocery in its west half and a 24-hour laundromat in its east half (`4.60 m` flat parapet). Chosen as the fourth and largest of the four "next buildings" (`12.0 × 10.0 m` footprint).
- **Access**: Step-free flush grade-level entry through twin `1.40 × 2.30 m` front doorways (`+Z`, Bottom Road) — one into the grocery, one into the laundromat — plus an internal `1.20 × 2.20 m` connecting doorway and a flush `1.10 × 2.20 m` rear alley delivery door (`-Z`), all measured cleanly for the `0.70 × 1.80 m` player.
- **No currency units**: Wash cycles, milk cartons, and rents use relative phrasing only.

---

## Why Oxgate lacks it (argued directly from `docs/towns/oxgate.md`)

Sections A through J supplied Oxgate's Main Street shopfronts, downtown churches, Beepis cereal and glass works, lumber yard, substation, riverside park, hospital flats, and fairgrounds — yet left one explicit district service unbuilt in `docs/towns/oxgate.md`:

> *"The town's services, each in its district's detail drawing (added 2026-12-14, after the placement was agreed): the police station downtown, a block from the green; **the flats' grocery and laundromat on Bottom Road**; the town's water tower by the mall; the power substation at the viaduct's foot."* (`docs/towns/oxgate.md`, item 41)

> *"The river flats: 414 kit houses on 10 m lots, shotgun houses (5.2 by 17.3 m) and gable cottages (8.1 by 15.4 m)... The streets are the company's, named for the trade: Kiln, Sand, Flint, Lime, Ash, Cullet, Bottle, Soda, Potash, Furnace."* (`docs/towns/oxgate.md`, Detail Drawing 3)

Cut off from downtown by the Beepis glass works and from the east-side highway strip by the first railroad, the four hundred working-class shotgun houses of the River Flats cannot depend on Main Street or the strip mall for daily milk, bread, or clean work clothes — especially when a freight train stops across the Bottom Road level crossing. Building **`oxgate_flats_corner`** gives the River Flats its exact missing anchor on Bottom Road.

---

## Why it is here (Star Trek V)

Built in 1958 out of painted cinder block with a red-brick street veneer wrapped round its front and east corner, the building started life as a two-bay neighbourhood grocery and barber shop serving the glass-works shift families on Kiln, Flint, and Cullet Streets. When the barber retired in 1986, the landlord plumbed heavy drains through the concrete slab of the east bay, dropped six stainless front-loading washers and dryers down the east wall, and cut a connecting interior door so one evening clerk on the grocery till could keep an eye on both rooms.

In 2030, the **Bottom Road Market** half is where Flats families grab milk, eggs, tinned chilli, cold cans, and bottled water without crossing the railroad tracks, while **Flats Wash** next door stays lit all night under fluorescent tubes — glass-works hands washing cullet dust out of denim, retirees folding sheets at the central timber table, and everyone topping off jugs at the glowing wall-mounted filtered-water and tap-to-wash terminal beside the back wall.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Bottom Road, `-Y` in Blender); rear service alley faces `-Z` (`+Y` in Blender); corner side street faces `+X` (east); adjoining lot faces `-X` (west).

- **Footprint**: `12.00 m` wide (`x = -6.00 .. +6.00`) × `10.00 m` deep (`z = -5.00 .. +5.00`), plus a `1.10 m`-deep cantilevered painted-steel front canopy (`z = +5.00 .. +6.10`, underside `2.86 m`, top `3.04 m`) running cleanly across the front without blocking the sidewalk with posts.
- **Heights**:
  - Concrete floor slab: `y = 0.00 .. 0.04 m` (flush to Bottom Road sidewalk).
  - Outer walls: `0.30 m` thick — weathered red brick (`#9a5543`) on the `+Z` front and `+X` corner return, painted pale cinder block (`#b8b2a2`) on the `-X` party wall and `-Z` alley wall, rising cleanly to `y = 4.60 m` parapet height capped by `0.10 m` limestone coping (`y = 4.60 .. 4.70 m`).
  - Flat roof deck: dark tar-and-gravel slab seated inside the parapet at `y = 3.92 .. 4.06 m`, ceiling underside at `y = 3.60 m` (`3.56 m` clear interior height). Rooftop equipment grounded cleanly on `y = 4.06 m`: one steel HVAC box (`1.80 × 0.85 × 1.30 m` at `x = -2.40, z = -1.20`) and two galvanized dryer-exhaust vent hoods (`x = +4.40`, `z = -1.60` and `+0.40`).
  - Footing skirt: extends `0.50 m` below grade (`y = -0.50 .. 0.00 m`).
- **Walkable interior layout (`11.40 × 9.40 m`, split cleanly at `x = 0.00` by a `0.16 m` painted block wall with a flush `1.20 × 2.20 m` connecting doorway at `z = +1.40`)**:
  - **West half — Bottom Road Market (`x = -5.70 .. -0.08, z = -4.70 .. +4.70`)**:
    - Flush `1.40 × 2.30 m` front entry door (`x = -4.30, z = +5.00`) and `3.20 × 2.00 m` front display window (`x = -1.80, sill: 0.65 m`).
    - Checkout `counter` (`x = -4.60, z = +2.30`), two parallel grocery gondola `shelf` racks (`x = -1.60` and `-3.40`, `z = -0.60`, leaving `>= 1.20 m` clear aisles), tall chilled dairy & drinks cooler along the north wall (`x = -1.80, z = -4.30`), and a flush `1.10 × 2.20 m` rear alley stock door (`x = -4.40, z = -5.00`) with two stacked delivery crates beside it.
  - **East half — Flats Wash (`x = +0.08 .. +5.70, z = -4.70 .. +4.70`)**:
    - Flush `1.40 × 2.30 m` front entry door (`x = +1.60, z = +5.00`), `3.00 × 2.00 m` front glass window (`x = +4.00, sill: 0.65 m`), and a `2.80 × 1.80 m` east corner street window (`x = +6.00, z = +2.20, sill: 0.85 m`).
    - Six stainless front-loading washer/dryer units banked along the east wall (`x = +5.22`, `z = -3.80 .. +0.20`, with dark round door portholes), a central timber folding `table` (`x = +2.70, z = +0.30`), a painted waiting `bench` under the front window (`x = +4.00, z = +4.20`), and a **2030 One Note Different Tap-to-Wash & Filtered Water Refill Kiosk** (`x = +0.52, z = -3.50`, steel cabinet with glowing cyan refill/cycle status screen) mounted against the centre wall.
- **Exterior details**:
  - Separate named **`sign_panel`** (`10.60 × 0.60 m`) bolted cleanly onto the brick parapet band above the `3.04 m` cantilevered canopy (`y = 3.55 .. 4.15 m`, `z = +5.05..+5.13`), well below the `4.60 m` stone coping with zero overlap!
  - Two steel protective bollards grounded in front of the east corner brick pier (`x = +5.80` and `+6.30`, `z = +5.40`) where Bottom Road lorries turn tight past the glass works.

---

## Doors and access

Checked against `staging/gemini/access.md` (`0.70 × 1.80 m` player):

| Opening | Wall | Centre (x, z) | Clear Width | Clear Height | Threshold | Notes |
|---|---|---|---|---|---|---|
| Grocery entrance | `+Z` (Bottom Rd) | `(-4.30, +5.00)` | `1.40 m` | `2.30 m` | `0.00 m` (flush) | Step-free entry under cantilevered canopy. |
| Laundromat entrance | `+Z` (Bottom Rd) | `(+1.60, +5.00)` | `1.40 m` | `2.30 m` | `0.00 m` (flush) | Open 24 hours; step-free entry. |
| Interior pass-through | Interior (`x = 0.00`) | `(0.00, +1.40)` | `1.20 m` | `2.20 m` | `0.00 m` (flush) | Connects grocery aisles directly to laundromat floor. |
| Rear stockroom door | `-Z` (alley) | `(-4.40, -5.00)` | `1.10 m` | `2.20 m` | `0.00 m` (flush) | Flush grade-level alley delivery door. |

All walls, trim, canopy, and parapet parts are `>= 0.04 m` thick (above the `3 cm` minimum).

---

## Three things a player can use

Grounded in `docs/objects.md`:

1. **The laundromat folding table and waiting bench (sit/cover/carry)**
   - **What they are**: The central folding table (`x = +2.70, z = +0.30`) and front-window bench (`x = +4.00, z = +4.20`) inside the 24-hour glazed east bay.
   - **Use**: Sit under the fluorescent lights watching Bottom Road traffic and freight trains cross the east tracks, or duck behind the solid folding table and row of six steel washers if a chase spills off the Flats.
   - **Before You, After You**: Glass-works shift hands fold shirts here at `22:30` while dryers thump along the east wall; by `03:00` the warm empty bench is the brightest refuge south of Viaduct Street.

2. **The 2030 tap-to-wash & filtered water refill kiosk (One Note Different prop — inspect/use/cover)**
   - **What it is**: The glowing cyan-screened steel terminal against the centre partition (`x = +0.52, z = -3.50`) that unlocks washers by phone tap and dispenses filtered drinking water into Flats residents' five-gallon jugs.
   - **Use**: Inspect the live machine countdowns, refill a container, or wedge behind it beside the internal doorway (`x = 0.00, z = +1.40`) linking both halves of the shop.
   - **Before You, After You**: Residents queue here with plastic jugs on humid evenings because the old iron mains under Kiln and Cullet Streets still taste rusty after heavy rain.

3. **The three-door indoor loop (grocery front -> interior pass-through -> laundromat front / rear alley door)**
   - **What it is**: Twin `+Z` Bottom Road doors (`6 m` apart), the central connecting doorway (`x = 0.00`), and the `-Z` rear alley door (`x = -4.40`).
   - **Use**: Duck in through the 24-hour laundromat door, cut straight across into the grocery aisles past the rear delivery crates, and slip out into the dark Flats alley behind the block.
   - **Before You, After You**: Shoppers regularly pop through the middle door to grab detergent off the west shelf without walking back out into the snow or rain.

---

## Who works here

Exact `mods/base/people/jobs.json` schema:

```json
[
  { "name": "Flats grocer", "at": ["base:oxgate_flats_corner"], "share": 1, "hours": [7, 15], "only_near": true },
  { "name": "Evening clerk", "at": ["base:oxgate_flats_corner"], "share": 1, "hours": [15, 23], "only_near": true }
]
```

- **Flats grocer** (`07:00–15:00`): Opens the west market at seven, takes dairy crates in through the `-Z` alley door, wipes the six stainless washer doors before the morning rush, and clears lint traps on the east wall.
- **Evening clerk** (`15:00–23:00`): Runs the west checkout counter through the glass-works shift change, resets the cyan tap-to-wash terminal when someone's card hangs, and locks the interior pass-through door at eleven while leaving the east laundromat open overnight.

---

## Who lives here

Nobody lives inside the single-storey block (`0` residents). Both clerks walk over from the shotgun houses two streets north on Flint and Soda Streets.

---

## What people say

Exact `mods/base/talk/` schema (four lines per job, One Note Different):

```json
{
  "about": "Lines for staff at Bottom Road Market & Flats Wash in Oxgate (oxgate_flats_corner).",
  "lines": [
    {
      "id": "oxgate_flats_grocer_01",
      "job": "Flats grocer",
      "text": "When a grain train stops across the Bottom Road crossing, half the Flats shops in here instead of sitting twenty minutes behind the gates."
    },
    {
      "id": "oxgate_flats_grocer_02",
      "job": "Flats grocer",
      "text": "Washers went tap-only two winters ago, and I still keep a jam jar of coins behind the counter for the one old spin dryer that won't take a phone."
    },
    {
      "id": "oxgate_flats_grocer_03",
      "job": "Flats grocer",
      "text": "Glass-works hands fill five-gallon jugs off our back water kiosk every Friday — say the old pipes down Cullet Street taste like wet pennies."
    },
    {
      "id": "oxgate_flats_grocer_04",
      "job": "Flats grocer",
      "text": "Put two steel bollards outside the east corner after a cullet truck clipped our brickwork turning toward the bridge."
    },
    {
      "id": "oxgate_flats_clerk_01",
      "job": "Evening clerk",
      "text": "Grocery shutters come down at eleven, laundromat stays open all night — just don't prop the middle door open or the cold air kills my heater."
    },
    {
      "id": "oxgate_flats_clerk_02",
      "job": "Evening clerk",
      "text": "The machines text your phone when the spin finishes now, so half the neighbourhood leaves baskets sitting on the folding table till midnight."
    },
    {
      "id": "oxgate_flats_clerk_03",
      "job": "Evening clerk",
      "text": "Milk's in the north cooler, soap powder's on the middle rack, and the rear alley door's for deliveries — not a shortcut to Ash Street."
    },
    {
      "id": "oxgate_flats_clerk_04",
      "job": "Evening clerk",
      "text": "You can hear the glass furnaces hum right through the concrete floor after ten; keeps the place cosy in January."
    }
  ]
}
```

---

## Its sign

- **Main parapet fascia (`sign_panel`, `10.60 × 0.60 m` above the cantilevered canopy)**: Split two-colour painted aluminium signboard mounted cleanly on the brick parapet:
  - West half: warm grocery ochre-yellow `#d6a336` with dark charcoal block capitals **`BOTTOM ROAD MARKET · GROCERIES & COLD DRINKS`**.
  - East half: clean laundromat teal-blue `#2f788a` with crisp white block capitals **`FLATS WASH · 24 HR COIN & TAP LAUNDRY`**.

---

## What a player will try (the What If rule)

1. **Drive a pickup straight through the `3.00 × 2.00 m` front glass window of Flats Wash, smash the folding table, and try to punch straight through the `1.20 m` interior doorway into the grocery aisles.**
   - *What happens*: The corner street approach gives a clean run-up straight through the wide front glass — scattering the waiting bench and folding table across the concrete slab while the six steel washers along the east wall bounce a bumper back toward the centre partition.

2. **Use the rear delivery crates in the `-Z` alley to climb up onto the `4.06 m` flat tar roof beside the HVAC box and twin dryer vents.**
   - *What happens*: Because the `0.55 m` brick parapet wraps all four sides of the `12 × 10 m` flat roof, it forms an ideal low rooftop perch overlooking Bottom Road, the level crossing, and the shotgun-house rooftops of the River Flats.

3. **Weave on foot straight through all three exterior doorways (in via Flats Wash, through the middle wall into Bottom Road Market, out the `-Z` alley stock door) to lose a pursuing patrol car.**
   - *What happens*: Patrol cars circling the Bottom Road corner have to loop all the way around the block while the player cuts clean through two separate illuminated storefronts in five seconds.

Next: staging/gemini/oxgate_flats_corner.py.
