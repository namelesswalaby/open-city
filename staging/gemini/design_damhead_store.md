# Design: Damhead Provisions & Ice Cream (`damhead_store`)

## Chosen

- **Town**: Damhead (`staging/gemini/town_damhead.md`, `docs/towns/damhead.md`), sited on Upper Street (`base:damhead_upper`) opposite `Orme's Bakehouse` and on the footpath toward the courthouse green and the rail-trail.
- **Building**: **`damhead_store`** — **Tanner's Provisions & Scoops**, a compact `10.0 × 8.0 m` single-storey-with-attic gritstone-and-timber corner grocer, ice-cream hatch, and evening locals' snack counter. Chosen as the smallest of the four "next buildings" (`10.0 × 8.0 m` footprint, `5.90 m` ridge).
- **Access**: Completely step-free entry from Upper Street (`+Z`) through a `1.40 × 2.30 m` flush doorway and a `1.10 × 2.20 m` flush rear delivery doorway on `-Z` (measured cleanly for the `0.70 × 1.80 m` player with zero kerb drop).
- **No currency units**: Relative price phrasing only ("half what Spillway charges").

---

## Why Damhead lacks it (argued from `town_damhead.md` and `docs/towns/damhead.md`)

`staging/gemini/town_damhead.md` identifies a sharp daily fracture across Damhead:

> *"Once Orme's Bakehouse drops its grey shutter at 13:00, there is nowhere left in town to buy ordinary groceries or a cheap supper — only Spillway's white-linen terrace and The Weir & Dormer's bar, charging twice what the same glass costs in Stanehollow."* (`town_damhead.md`, "What they complain about")

> *"Old Damhead's working families want to keep their children in the valley without getting priced out by city money... and get a plain loaf and pint without driving forty minutes back down Lake Road."* (`town_damhead.md`, "What its people want")

At the same time, `docs/towns/damhead.md` defines the town's signature evening experience as the **8:30 summer walk**: leaving your flat, walking past a concert on the green, **getting ice cream on Upper Street**, and strolling out to overlook the reservoir at sunset. Today, `base:damhead_upper` holds only `Orme's Bakehouse` (shuttered at 13:00). Adding **`damhead_store`** directly bridges both halves of Damhead: an honest Upper Street stone shop that sells milk, tins, hot soup, and evening bottles to working locals until `21:30`, while flipping up its timber sidewalk ice-cream hatch on summer evenings for families walking down to the water.

---

## Why it is here (Star Trek V)

Built in 1888 as a stone cart-shed and dry-goods cellar two doors from Orme's Bakehouse, the little building sat just above the 1913 waterline when the Works Board drowned Lower Street. Through the resort decades of the 1930s it sold postcards, bait, and penny cones to car-line day-trippers; after the war it shrank back into a plain village grocer kept by the Tanner family.

Today, Vane & Kettle's estate agents have offered three times to buy the freehold and turn it into a linen boutique, and old Ruth Tanner's nephew keeps refusing because Damhead's water engineers, boathouse hands, and Upper Street retirees would have to drive twenty minutes just for tea bags and fuse wire. To cover rising county rates without turning into another glass-and-cedar lounge, the shop runs two trades under one slate roof: grocery shelves and a chilled bottle cabinet inside from `07:00` to `21:30`, and a painted timber **ice-cream serving hatch** cut into the east bay of the Upper Street front for the evening walkers heading down to the reservoir overlook.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Upper Street, `-Y` in Blender); rear service yard faces `-Z` (`+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `10.00 m` wide (`x = -5.00 .. +5.00`) × `8.00 m` deep (`z = -4.00 .. +4.00`), plus a `1.40 m` deep front timber awning canopy (`z = +4.00 .. +5.40`, clearance `2.65 m` above grade) supported by three square painted timber posts at `x = -4.60, 0.00, +4.60`.
- **Heights**:
  - Ground floor slab: `y = 0.00 .. 0.04 m` (bevelled stone threshold flush to pavement).
  - Outer walls: `0.30 m` thick dressed gritstone (`#9c9484`) over a `0.60 m` dark-stone plinth (`#6e685e`), eaves at `y = 3.60 m`, ceiling clear height `3.30 m`.
  - Pitched roof: dark slate (`#454b52`), gable ends east and west (`±X`), ridge running east-west at `y = 5.90 m`, `0.35 m` overhang on front and back eaves, stone chimney stack (`0.90 × 0.90 m`) rising on the west gable to `y = 6.65 m`.
  - Footing skirt: extends `0.50 m` below grade (`y = -0.50 .. 0.00 m`) so the shop seats cleanly on Upper Street's slight slope.
- **Walkable interior layout (`9.40 × 7.40 m` clear floor)**:
  - **Main shop floor (`x = -4.70 .. +4.70, z = -1.60 .. +3.70`)**:
    - West grocery aisle (`x = -4.40 .. -1.60`): wall shelving along `-X` (`3.80 m` run) and one central double-sided island gondola (`2.60 × 0.90 × 1.35 m` at `x = -1.60, z = +1.00`), leaving `>= 1.50 m` clear aisle all round.
    - East service & scoop counter (`x = +1.30 .. +4.40, z = +0.40 .. +3.50`): L-shaped painted timber counter (`y = 0.96 m`) with a glazed ice-cream dipping chest directly behind the `+Z` serving hatch (`x = +2.60`), plus a tall chilled drinks cabinet against the east wall (`x = +4.20, z = -0.50`).
    - Warm timber floor (`#7d6850`), cream plastered inner walls (`#dfd8c6`), two ceiling strip-lamp battens at `y = 3.24 m`.
  - **Rear stockroom (`x = -4.70 .. +4.70, z = -3.70 .. -1.60`)**:
    - Separated by a `0.16 m` timber-and-plaster partition at `z = -1.60` with an open `1.20 × 2.20 m` interior doorway at `x = -0.60` and a serving pass-through behind the counter.
    - Holds a wooden delivery pallet/crate rack along the west wall and a spare bottle-chiller chest against the east wall.
- **Exterior details**:
  - Front (`+Z`): dark heritage-green timber shopfront surround (`#2e4b3c`), recessed `1.40 × 2.30 m` double door (`x = -1.80`), left display window (`2.20 × 1.70 m`, sill `0.75 m`, `x = -3.65`), right openable ice-cream hatch window (`2.20 × 1.15 m`, sill `1.00 m`, `x = +2.60`) with a hinged timber counter shelf (`0.35 m` deep) projecting out onto the pavement under the awning, and a painted wooden bench tucked beneath the left window.
  - Signboard (`sign_panel`): `5.80 × 0.72 m` painted timber fascia mounted directly above the awning beam (`y = 2.95 .. 3.67 m`, `z = +4.12 m`), cream lettering on deep heritage green `#2e4b3c`.
  - One Note Different (2030): a compact solar-topped community parcel drop-box (`0.60 × 0.45 × 1.35 m`, slate grey with an amber status strip) bolted to the west gable outside the awning where Upper Street locals pick up online deliveries without paying resort-address courier surcharges.

---

## Doors and access

Checked against `staging/gemini/access.md` (`0.70 × 1.80 m` player):

| Opening | Wall | Centre (x, z) | Clear Width | Clear Height | Threshold | Notes |
|---|---|---|---|---|---|---|
| Front shop door | `+Z` (Upper Street) | `(-1.80, +4.00)` | `1.40 m` | `2.30 m` | `0.00 m` (flush) | Open double-leaf timber doorway under the awning; 2× player width, step-free. |
| Ice-cream hatch | `+Z` (Upper Street) | `(+2.60, +4.00)` | `2.20 m` | `1.15 m` | `1.00 m` sill | Open counter hatch with `0.35 m` exterior timber shelf; walk-up ordering from the pavement. |
| Stockroom door | Interior (`z = -1.60`) | `(-0.60, -1.60)` | `1.20 m` | `2.20 m` | `0.00 m` (flush) | Connects main shop floor to rear stockroom. |
| Rear delivery door | `-Z` (service lane) | `(+0.80, -4.00)` | `1.10 m` | `2.20 m` | `0.00 m` (flush) | Flush grade-level delivery entry; unlocked during shop hours. |

All walls and roof elements are `>= 0.04 m` thick (exceeding the `3 cm` minimum).

---

## Three things a player can use

Grounded in `docs/objects.md`:

1. **The pavement ice-cream hatch and exterior timber bench (`base:bench`, medium — sit/push/vault)**
   - **What it is**: The `2.20 m` wide serving hatch (`sill: 1.00 m`) on the Upper Street front and the wooden bench set under the west display window beneath the `1.40 m` awning.
   - **Use**: Sit on the shaded bench watching Upper Street traffic roll toward Orme's Bakehouse and the courthouse green, order across the exterior counter shelf, or vault straight over the `1.00 m` hatch sill into the scoop counter area when the front doorway is crowded.
   - **Before You, After You**: Retirees sit on the bench at ten with newspapers; after `19:30` families walking the 8:30 trail queue along the east curb for cones. Drag the bench sideways across the front door and the counter hand has to squeeze round it waving a broom.

2. **The central grocery gondola and rear stockroom crates (`base:crate` × 2, medium — carry/stack)**
   - **What they are**: Delivery crates stacked inside the `-Z` rear stockroom right beside the flush `1.10 × 2.20 m` back door.
   - **Use**: Slip in from the quiet rear service lane to haul crates out into the street, stack them beside the west gable to climb onto the `2.65 m` awning roof, or jam the interior stockroom doorway.
   - **Before You, After You**: Early dairy and dry-goods vans unload crates at `06:45` before Upper Street fills with tourists. Leave them scattered across the rear lane and the baker from Orme's next door leans out shouting about blocked delivery turns.

3. **The gable-side community parcel locker (2030 One Note Different prop — inspect/stash/cover)**
   - **What it is**: The bolted slate-grey steel parcel box (`0.60 × 0.45 × 1.35 m`) mounted against the west gritstone wall outside the awning.
   - **Use**: Duck behind it as street cover, inspect the e-ink pickup screen, or use it as a climbing step onto the `3.60 m` eaves alongside a stacked crate.
   - **Before You, After You**: Upper Street locals collect online parcels here after work because city couriers refuse to weave down Damhead's narrow lanes past `18:00`.

---

## Who works here

Exact `mods/base/people/jobs.json` schema:

```json
[
  { "name": "Provisions grocer", "at": ["base:damhead_upper"], "share": 1, "hours": [7, 15] },
  { "name": "Scoop counter hand", "at": ["base:damhead_upper"], "share": 1, "hours": [14, 22] }
]
```

- **Provisions grocer** (`07:00–15:00`): Takes early bread trays across Upper Street from Orme's Bakehouse, stocks the west grocery shelves and rear crates, and serves morning water engineers and Upper Street households.
- **Scoop counter hand** (`14:00–22:00`): Opens the timber Upper Street ice-cream hatch for afternoon walkers and the 8:30 concert-to-reservoir crowd while keeping the evening groceries and cold bottles open until `21:30`.

---

## Who lives here

One caretaker-owner flat sits inside the pitched gable attic above the ceiling (not walkable in the initial model), representing the nephew who refused to sell the freehold to Vane & Kettle:

```json
{
  "base:damhead_store": 1
}
```

---

## What people say

Exact `mods/base/talk/` schema (four lines per job, One Note Different):

```json
{
  "about": "Lines for staff at Tanner's Provisions & Scoops in Damhead (damhead_store).",
  "lines": [
    {
      "id": "damhead_store_grocer_01",
      "job": "Provisions grocer",
      "text": "Orme's shuts at one and half the town thinks the valley closes with it — we've still got milk, tins, and plain tea right through half nine."
    },
    {
      "id": "damhead_store_grocer_02",
      "job": "Provisions grocer",
      "text": "Vane and Kettle slide a handwritten buyout card under my door every spring; I use them to prop the wobble under the biscuit rack."
    },
    {
      "id": "damhead_store_grocer_03",
      "job": "Provisions grocer",
      "text": "Put that solar parcel locker on the west gable so our neighbours stop paying city couriers twice over just to find Upper Street."
    },
    {
      "id": "damhead_store_grocer_04",
      "job": "Provisions grocer",
      "text": "Water engineers stop in at seven sharp before walking out onto the dam crest — only customers left who still ask for salted butter in a paper wrap."
    },
    {
      "id": "damhead_store_scoop_01",
      "job": "Scoop counter hand",
      "text": "Hatch goes up at two and stays up till the band finishes on the green; half the walkers down to the reservoir stop here with cones."
    },
    {
      "id": "damhead_store_scoop_02",
      "job": "Scoop counter hand",
      "text": "Same scoop costs half what Spillway charges for a spoonful of sorbet down on the promenade, and you don't need a booking to sit on our bench."
    },
    {
      "id": "damhead_store_scoop_03",
      "job": "Scoop counter hand",
      "text": "Freezer monitors its own compressor on my phone now, which is great until it pings me at three in the morning over a loose door gasket."
    },
    {
      "id": "damhead_store_scoop_04",
      "job": "Scoop counter hand",
      "text": "Mind the timber shelf when you lean on the hatch — kids from the terrace climb up it trying to see which tub's left in the back."
    }
  ]
}
```

---

## Its sign

- **Main fascia (`sign_panel`, `5.80 × 0.72 m` above the awning)**: Deep heritage green `#2e4b3c` painted timber board framed with thin cream beading `#ebe4d0`, hand-lettered serif capitals in warm cream `#ebe4d0`:
  - **`TANNER'S PROVISIONS & SCOOPS · UPPER STREET · EST. 1888`**
- **Hatch wing board (beside the `2.20 m` east window)**: Small chalk-slate board `#2a2e32` with white script: **`MILK · GROCERIES · EVENING CONES · OPEN TILL 9:30`**.

---

## What a player will try (the What If rule)

1. **Vault straight through the `2.20 m` open ice-cream hatch (`sill: 1.00 m`) behind the counter, sprint through the rear stockroom, and pop out the `-Z` delivery door to shake a chase along Upper Street.**
   - *What happens*: The straight line from Upper Street over the scoop chest, past the stockroom doorway (`x = -0.60`), and out the rear delivery door (`x = +0.80`) turns the quiet corner grocer into a clean 8-metre cut-through that cars cannot follow.

2. **Pull a sedan onto the pavement under the `2.65 m` awning clearance to order ice cream from the driver's window.**
   - *What happens*: The `4.60 m` span between the central and east awning posts (`x = 0.00` and `x = +4.60`) fits a car bonnet right up against the `0.35 m` exterior counter shelf — scattering the bench and sending evening walkers scrambling off the kerb while the scoop hand slams the hatch shutter.

3. **Stack the rear stockroom crates beside the west parcel locker to climb onto the `2.65 m` awning and up the pitched slate roof (`5.90 m` ridge).**
   - *What happens*: From the slate ridge next to the west gritstone chimney, the player gets an unobstructed view straight across Upper Street to Orme's Bakehouse and down the hillside toward Damhead Water.

Next: staging/gemini/damhead_store.py.
