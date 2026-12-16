# Building Sheet: `walabys_store` (Walaby's Road Stop — Exit 204)

## Chosen
- **Block**: `base:walabys_store` (`mods/base/blocks/walabys_store.tscn`, title `"Walaby's Road Stop"`, Exit 204, paired with the surrounding `walabys_fuel.tscn` / `walabys_fuel_pair.tscn` 80-pump travel-centre forecourt).
- **Model & scene** (`art/walabys_store.py`, `96.0 × 76.0 m` flagship walk-in roadside travel centre, rotated `180°` in `walabys_store.tscn` so its local `+Z` twin porticoes face north onto the fuel apron; `walk_in = true`, `11` warm ceiling `OmniLight3D` fixtures):
  - **Exterior**: warm `#d6c7ae` sandstone stucco trimmed in `#5c161e` maroon and `#e5a428` gold, `72 m` raised clerestory gable spine rising to `14.05 m` with a gold ridge cap, central `16.6 m` stepped pyramidal lantern tower, giant gold-and-maroon `WALABY'S` sign (`Label3D` at local `(0, 5.5, 36.4)`), twin `5.6 × 3.4 m` front porticoes (`entrance_door` at `x = -18`, `exit_door` at `x = +18`), two `4.4 × 4.2 m` rear loading dock openings (`rear_dock_west` `x = +16`, `rear_dock_east` `x = +32`) under a `32 m` steel rear canopy, and an east `2.4 × 2.8 m` staff door (`staff_east_door`).
  - **Walkable interior (`>= 3.0 m` clear aisles everywhere)**:
    - Six modular maroon-and-oak checkout tills (`tills_bank`, `x = -8..+12, z = +25.0`),
    - Four `16 m` west merchandise gondola aisles (`x = -40..-22`) with gold end-cap displays,
    - Center-west **`12.0 × 5.2 m` Famous Jerky Counter** (`jerky_counter`, `x = -3, z = +3`) with `10.6 m` glass display case under a suspended maroon-and-gold canopy,
    - Center-east **`16.0 m` Kangaroo Taco Counter** (`taco_counter`, terracotta `#b64b2e` & oak, stainless prep line and exhaust hood behind, `6.0 m` oak condiment & salsa island in front at `z = +10.5`, plus four east-window oak-and-maroon dining booths at `x = +42.5`),
    - **Spotless Restroom Wing** (`restroom_entry` at `x = -32, z = -14`: `4.4 m` corridor opening into twin West & East bays with `8.0 m` stainless washbasin counters),
    - **Back-of-House & Loading Zone** (`service_pass_door` at `x = +4, z = -14`, two `10 m × 3.6 m` steel pallet racks, direct drive-up access to both `4.4 m` rear docks).
- **Currency**: omitted / relative only; no real-world travel centres, brands, or people.

---

## Why it is here (Star Trek V)

Walaby's Road Stop at Exit 204 is a monument to motivated 2030 roadside excess: an eighty-pump mega travel centre with a `96 × 76 m` store floor that spams turnaround boards for forty miles in both directions advertising **kangaroo tacos**, smoked jerky by the half-kilo, and *"the cleanest stainless washbasins between Oxgate and the coast."* The economics are brutally simple: long-haul hauliers, weekend Damhead traffic, and regional commuters gladly burn an extra ten minutes off the highway for cheap fuel, immaculate restrooms, and hot food at 03:00 — and once they walk through the `5.6 m` maroon portico for a paper tray of tacos, half of them leave carrying a novelty hoodie, a cooler bag, and three flavours of jerky from the central glass island.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (24-hour highway travel-centre staffing):

```json
[
  { "name": "Walaby's taco cook", "at": ["base:walabys_store"], "share": 3, "hours": [5, 17] },
  { "name": "Walaby's night cook", "at": ["base:walabys_store"], "share": 2, "hours": [17, 5] },
  { "name": "Walaby's jerky clerk", "at": ["base:walabys_store"], "share": 2, "hours": [7, 23] },
  { "name": "Walaby's cashier", "at": ["base:walabys_store"], "share": 4, "hours": [6, 22] },
  { "name": "Walaby's restroom attendant", "at": ["base:walabys_store"], "share": 2, "hours": [0, 24] },
  { "name": "Walaby's dock hand", "at": ["base:walabys_store"], "share": 2, "hours": [4, 16] }
]
```

*(Two shifts of cooks keep the `16 m` terracotta Kangaroo Taco Counter sizzling round the clock; jerky clerks weigh spiced cuts behind the `10.6 m` central glass case; cashiers staff the six front maroon-and-oak tills; dedicated attendants polish the twin `8.0 m` stainless washbasin wings nonstop because the spotless-restrooms reputation is half the billboards; dock hands roll pallet stock off both `4.4 m` rear docks onto the `3.6 m` steel racks.)*

---

## Who lives here

Nobody lives in `base:walabys_store` (not listed in `mods/base/people/homes.json`). Even at 04:00 on a Tuesday, however, the `96 m` floor is busier than most town squares — all eleven warm ceiling lights stay on full blast, the taco grill hood hums, and travellers wander between the jerky island and the eighty lit pumps outside.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The `16 m` Kangaroo Taco Counter, oak salsa island & east-window dining booths**
   - **Where**: east side of the concourse (`taco_counter` at local `(24, 0.52, 4.0)`, `6.0 m` oak condiment & salsa island at `(24, 0.50, 10.5)`, and four oak-and-maroon window dining booths along `x = +42.5, z = 14, 7, 0, -7`, each with twin `2.2 m` maroon benches at `0.44 m` seat height — `sit` verb per `docs/objects.md`).
   - **When used**: order a hot kangaroo taco basket over the terracotta counter (generous health/stamina refill), stop at the oak salsa island to pick mild or blister-hot sauce, and sit (`[E] Sit`) in one of the four maroon east-window booths looking out across the service lane.
   - **Before You, After You**: before you walk up to the terracotta counter, a cook in a maroon apron shouts *"Fresh kangaroo off the flat-top!"* under the stainless hood while two truckers load paper cups at the oak salsa island; after you sit down or leave, a family of Damhead tourists takes the booth behind you spreading maps across the `2.4 m` oak table.

2. **The `12 m` central Famous Jerky Counter (`jerky_counter`) & six checkout tills (`tills_bank`)**
   - **Where**: center-west island beneath the suspended gold-trimmed canopy (local `(-3, 0.52, 3.0)`, `10.6 m` glass display case walkable on all four sides) and the six maroon-and-oak front tills (`z = +25.0, x = -8..+12`).
   - **When used**: sample or buy pocket-packed peppered, sweet-glaze, or smoky jerky from the glass island (portable pocket heal item) or browse the four `16 m` west merchandise aisles (`x = -40..-22`) for travel gear and pay at any of the six tills.
   - **Before You, After You**: before you circle the island, a jerky clerk holds up a paper cone behind the glass case for a hesitating driver while three customers queue at till 2 (`x = -4`) carrying oversized travel mugs; after you move on, the clerk wipes fingerprints off the glass case and adjusts the tray stack.

3. **The twin spotless Restroom Wing (`restroom_entry`) & drive-through rear loading docks (`rear_dock_west`/`east`)**
   - **Where**: back-west corridor (`(-32, 0.04, -14.0)`, `4.4 m` wide into West & East bays with `8.0 m` stainless washbasins) and back-east loading zone (`service_pass_door` at `x = +4, z = -14`, opening onto two `4.4 × 4.2 m` rear bay doors at `x = +16` and `+32` under the `32 m` rear steel canopy).
   - **When used**: duck into the gleaming restroom wing to wash off road grime or break line-of-sight cleanly off the main floor, or cut straight through `service_pass_door` past the two `3.6 m` steel pallet racks and out through either wide `4.4 m` open rear dock door onto the rear service road without crossing the front fuel apron.
   - **Before You, After You**: before you push into the restroom hall, an attendant in crisp maroon wipes down the `8.0 m` stainless counter and checks the soap dispensers; after you slip out through `rear_dock_east`, a dock hand rolls a pallet jack between the two steel racks muttering about the late meat delivery.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "walabys_cook_1",
      "job": ["Walaby's taco cook", "Walaby's night cook"],
      "text": "Fresh kangaroo tacos hitting the warmer! Mild green salsa on the left of the oak island, regret on the right."
    },
    {
      "id": "walabys_cook_2",
      "job": ["Walaby's taco cook", "Walaby's night cook"],
      "text": "People ask if it's really kangaroo. Buddy, with forty billboards on the highway, the trading board checks our invoices twice a month."
    },
    {
      "id": "walabys_cook_3",
      "job": ["Walaby's taco cook", "Walaby's night cook"],
      "hours": [0, 6],
      "text": "Three in the morning and we're still wrapping sixty tortillas an hour for the Wendwater night shift."
    },
    {
      "id": "walabys_cook_4",
      "job": ["Walaby's taco cook", "Walaby's night cook"],
      "mood": ["short"],
      "text": "Order from the terracotta side of the oak, not behind the stainless hood."
    },
    {
      "id": "walabys_jerky_1",
      "job": ["Walaby's jerky clerk"],
      "text": "Eleven flavours under ten metres of glass — smoked pepper outsells everything else two to one."
    },
    {
      "id": "walabys_jerky_2",
      "job": ["Walaby's jerky clerk"],
      "mood": ["warm"],
      "text": "Try a strip before you pick a bag. Nobody drives past Exit 204 hungry if I can help it."
    },
    {
      "id": "walabys_jerky_3",
      "job": ["Walaby's jerky clerk"],
      "mood": ["short"],
      "text": "Hands off the display glass — I spend half my shift polishing thumbprints off this canopy."
    },
    {
      "id": "walabys_jerky_4",
      "job": ["Walaby's jerky clerk"],
      "hours": [14, 22],
      "text": "Sunday evening rush heading back into Port Accord clears out the spicy trays before dusk."
    },
    {
      "id": "walabys_cash_1",
      "job": ["Walaby's cashier"],
      "text": "Six tills open, no self-scan cameras glaring at you. Drop your jerky and hoodies on the oak."
    },
    {
      "id": "walabys_cash_2",
      "job": ["Walaby's cashier"],
      "text": "Enter through the west portico, leave through the east — though half of Port Accord still walks straight against the runners."
    },
    {
      "id": "walabys_cash_3",
      "job": ["Walaby's cashier"],
      "mood": ["warm"],
      "text": "Eighty pumps outside and people still spend forty minutes wandering aisles one to four."
    },
    {
      "id": "walabys_cash_4",
      "job": ["Walaby's cashier"],
      "saw": "crime",
      "text": "Hey! That's a five-metre door for customers, not a drive-through lane! Call highway patrol!"
    },
    {
      "id": "walabys_rest_1",
      "job": ["Walaby's restroom attendant"],
      "text": "Eight metres of stainless sink in both bays, wiped every fifteen minutes. That's why the tour buses stop here."
    },
    {
      "id": "walabys_rest_2",
      "job": ["Walaby's restroom attendant"],
      "mood": ["short"],
      "text": "Mind the wet tiles — just mopped the west doorway."
    },
    {
      "id": "walabys_rest_3",
      "job": ["Walaby's restroom attendant"],
      "mood": ["warm"],
      "text": "Cleanest washrooms in the region, and you don't even have to buy a taco first."
    },
    {
      "id": "walabys_rest_4",
      "job": ["Walaby's restroom attendant"],
      "hours": [22, 6],
      "text": "Quiet hour round two in the morning — just long-haulers splashing cold water on their faces before the next stretch."
    },
    {
      "id": "walabys_dock_1",
      "job": ["Walaby's dock hand"],
      "hours": [4, 16],
      "text": "Two wide rear docks running nonstop just to keep four aisles and a jerky bar full."
    },
    {
      "id": "walabys_dock_2",
      "job": ["Walaby's dock hand"],
      "mood": ["short"],
      "text": "Staff pass-through's for pallet jacks, not shortcuts to the back road. Keep clear of the steel racks."
    },
    {
      "id": "walabys_dock_3",
      "job": ["Walaby's dock hand"],
      "text": "Every Monday morning a refrigerated lorry backs into dock east stacked floor to ceiling with kangaroo crates."
    },
    {
      "id": "walabys_dock_4",
      "job": ["Walaby's dock hand"],
      "mood": ["warm"],
      "text": "East service door's unlocked all shift if you're delivering for Oxgate or Stanehollow."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **WALABY'S** (giant warm-gold `#e5a428` / `Color(1, 0.76, 0.27, 1)` bold display letters heavily outlined in deep maroon `#520d14` mounted at `y = 5.5 m` across the central front wall between the twin maroon-and-gold gable porticoes, crowned behind by the `16.6 m` stepped pyramidal lantern tower and the `72 m` gold-capped clerestory ridge).
- **Colours (hex)** (strictly matching `art/walabys_store.py` & `walabys_store.tscn`):
  - Signature maroon fascia, runners, till bases & dining benches: `#5c161e`
  - Highway gold lettering, ridge cap, chevron trim & end-caps: `#e5a428`
  - Warm stucco walls & cream crown trim: `#d6c7ae` / `#f2eadc`
  - Kangaroo Taco Counter terracotta & oak: `#b64b2e` / `#9e6e42`
  - Warm interior & portico lamps (`lamp`): `#fff5dc` (`Color(1, 0.91, 0.74, 1)`)
- **Lettering**: booming roadside serif-accented display capitals in glowing gold outlined in dark maroon, impossible to miss across eighty fuel pumps and reinforced by highway turnaround boards miles in every direction.

---

## What a player will try (the What If rule)

1. **Driving a car, Borg pickup, or even a full-size van straight through the giant `5.6 × 3.4 m` front `entrance_door` (zero bollards!), weaving right round the `12 m` Famous Jerky Counter, and roaring out the `5.6 × 3.4 m` `exit_door` — or straight through `service_pass_door` (`3.2 m` wide) and out `rear_dock_east` (`4.4 m` wide)!**: Because EVERY doorway along that route (`5.6 m` front entrance, `4.6 m` retail aisles, `4+ m` clearance around the jerky bar, `3.2 m` staff pass-through, and `4.4 m` rear loading docks) easily accommodates a full vehicle, a player can turn the entire `96 × 76 m` store into an indoor high-speed drive-through chase — sending shoppers diving behind the maroon tills and cooks vaulting the terracotta taco counter while leaving tyre marks straight down both maroon floor runners!
2. **Pulling a vehicle straight into the spotless Restroom Wing (`4.4 m` corridor, `2.6 m` bay doors) to hide from a highway patrol helicopter**: A compact sedan or dirt bike fits cleanly down the `4.4 m` restroom corridor and turns into either West or East restroom bay right beside the `8.0 m` stainless washbasin counters — completely hidden under the `96 × 76 m` slate roof while the restroom attendant sprints out waving a mop and shouting.
3. **Climbing onto the `1.9 m` west gondolas or vaulting the `1.08 m` Kangaroo Taco Counter and Jerky Island during a travel-centre standoff**: The wide open concourse and `7.4 m` ceiling turn the store into a huge multi-lane arena with solid cover at the six tills (`0.96 m`), the oak salsa island (`1.0 m`), the four oak dining booths, and the `3.6 m` rear pallet racks — and if police seal both front porticoes, the two `4.4 m` rear loading docks and east `2.4 m` staff door guarantee three clean escape routes onto the service road behind Exit 204.

Next: staging/gemini/sheet_fire_station.md.
