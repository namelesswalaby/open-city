# Building Sheet: `depot` (Port Accord Haulage & Fleet Depot)

## Chosen
- **Block**: `base:depot` (`mods/base/blocks/depot.json`, title `"Depot"`, representing Port Accord's working lorry and transit fleet depots in Depot Side and Northcar, `mods/base/lore/city.md` lines 303 & 386).
- **Structures & exact layout** (read directly from `mods/base/blocks/depot.json`):
  - **`warehouse`** (`pos [4, 0, -20]`, `44 × 9 × 24 m` windowless olive-grey `#6b6f5e` freight & transit shed along the north yard, lined along its south apron `z = -6.5` with `dumpster` × 2, `barrel` × 2, stacked `crate` × 3, and spare `tire`).
  - **`workshop`** (`pos [33, 0, 2.2]`, `11 × 5.5 × 12 m` red-brick `#8a5a48` pitched-roof vehicle repair shed on the east edge).
  - **`office`** (`pos [-26, 0, 12]`, `12 × 4 × 9 m` walk-in sand-rendered `#a39a86` yard dispatch office, `enterable: true`, `#6f6a60` concrete floor, `1.4 × 2.2 m` east door opening onto the bays + `5.0 × 1.6 m` south breakable `glass_pane` window): furnished with two dispatcher `desk`s & `chair`s, two filing `cabinet`s, `shelf`, and a four-chair crew break `table` (`[2.5, 0.39, 1]`).
  - **Yard**: six `10 m`-deep painted fleet bays (`x = -12..+24, z = 21`) holding three awake vehicles (forest-green `sedan`, cream `pickup`, sand-tan `van`), four `400 kg` concrete `barrier`s framing the south yard mouth (`z = 30`), and poplar/oak border strips around the perimeter.
- **Jobs**: preserves all four canonical `base:depot` rows verbatim from `mods/base/people/jobs.json` lines 18–20 and 32 (`Warehouse hand`, `Lorry driver`, `Bus driver`, `Mechanic`).
- **Currency**: omitted / relative only; no real-world hauliers, brands, or people.

---

## Why it is here (Star Trek V)

Port Accord's haulage yards grew out of the 1856 railway cattle pens and the 1955 electric-car barn — concrete aprons wide enough to swing six articulated lorries or city buses abreast without blocking the street. In 2030 MRMC's driverless buses have started taking over the main Circle routes, yet the municipal and independent freight depots still run from `05:00` every morning because heavy quarry wagons, rural deliveries to Damhead and Oxgate, and council service vans still need human drivers, live dispatch boards in `office`, and a brick `workshop` where someone knows how to bleed air brakes by hand.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (already present verbatim in `mods/base/people/jobs.json` lines 18–20, 32):

```json
[
  { "name": "Warehouse hand", "at": ["base:warehouses", "base:depot"], "share": 5, "hours": [6, 15] },
  { "name": "Lorry driver", "at": ["base:depot"], "share": 3, "hours": [5, 14] },
  { "name": "Bus driver", "at": ["base:terminal", "base:depot"], "share": 2, "hours": [6, 15] },
  { "name": "Mechanic", "at": ["base:filling_station", "base:depot"], "share": 2, "hours": [8, 17] }
]
```

*(Lorry drivers arrive first at `05:00` checking clipboards at the two `desk`s inside `office` before pulling out of the six painted bays; warehouse hands and bus drivers follow at `06:00` sorting `crate`s along the `44 m` warehouse apron and brewing tea round the four-chair break `table`; mechanics work `08:00–17:00` around `workshop` servicing fleet vans and tyres.)*

---

## Who lives here

Nobody lives in `base:depot` (not listed in `mods/base/people/homes.json`). After `17:00` the yard empties down to parked fleet vehicles, five yard lamps (`lamps`), and the occasional night lorry backing past the four concrete `barrier`s.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The walk-in yard dispatch `office` (`desk` × 2, `cabinet` × 2, four-chair crew `table`)**
   - **Where**: west flank of the concrete apron (`[-26, 0, 12]`), entered through the `1.4 × 2.2 m` east door: two dispatcher `desk`s (`armful` 45 kg), two `cabinet`s (`40 kg`), `shelf` (`60 kg`), and a four-chair crew break `table` (`30 kg`) overlooking the `5.0 m` south window.
   - **When used**: sit (`[E] Sit`) at the crew `table` to read the day's freight manifest and bus timetable pinned to the wall (naming deliveries to Oxgate, Stanehollow, and the docks), or rifle the filing `cabinet`s when the dispatchers step out onto the yard.
   - **Before You, After You**: before you push open the east door at `06:30`, a lorry driver and a bus driver sit across the break `table` trading complaints about Spine congestion while a clerk sorts waybills at the north `desk`; after you leave, the clerk walks across to `workshop` carrying a spare key tag.

2. **The three parked fleet vehicles in the painted bays (`base:sedan`, `base:pickup`, `base:van` at `z = 21`)**
   - **Where**: lined neatly nose-in across the six `10 m` white-striped bays (`[-9, 21]` green `sedan`, `[3, 21]` cream `pickup`, `[15, 21]` tan cargo `van`, all `asleep: false`), framed by `barrier` × 4 at `z = 30`.
   - **When used**: hop into the sand-tan cargo `van` (`enter` verb) for a sturdy unbranded delivery rig that blends straight into Yards and Collar traffic, or grab the cream `pickup` for fast heavy-duty hauling.
   - **Before You, After You**: before you cross the yard, a warehouse hand walks behind the tan `van` checking the rear latch before heading back toward the stacked `crate`s (`[24, -6.6]`); after you move on, a mechanic drives a service check past the east `barrier`s.

3. **The north warehouse loading apron (`crate` × 3, `barrel` × 2, `tire`, `dumpster` × 2)**
   - **Where**: lined along the south face of the `44 m` windowless `warehouse` (`z = -6.5..-7.0`): stacked wooden `crate` × 3 (`armful` 20 kg), steel `barrel` × 2 (`25 kg`), `tire` (`light` 9 kg), and twin `250 kg` `dumpster`s (`[-22, -6.5]` and `[30, -6.5]`).
   - **When used**: climb `crate` × 3 or `dumpster` (`climb` verb) for elevated cover during a yard shootout, or shove `barrel`s and `crate`s to block the narrow gap between `office` and the west `dumpster`.
   - **Before You, After You**: before you stroll past the warehouse wall, two warehouse hands restack `crate` (`[24.6, 1.5, -6.6]`) by hand and roll `tire` out of the puddle by `workshop`; after you leave, one kicks `barrel` back tight against the west wall.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "depot_hand_1",
      "job": ["Warehouse hand"],
      "hours": [6, 15],
      "text": "Forty-four metres of freight shed and half of it's spare bus doors and road salt for winter."
    },
    {
      "id": "depot_hand_2",
      "job": ["Warehouse hand"],
      "mood": ["short"],
      "text": "Keep off the stacked crates by the east corner — took me twenty minutes to balance that top one."
    },
    {
      "id": "depot_hand_3",
      "job": ["Warehouse hand"],
      "text": "Used to load straight off rail wagons here. Now it's all white vans racing the Collar lights."
    },
    {
      "id": "depot_hand_4",
      "job": ["Warehouse hand"],
      "mood": ["warm"],
      "text": "Kettle's always warm in the west office if you're delivering off the early shift."
    },
    {
      "id": "depot_lorry_1",
      "job": ["Lorry driver"],
      "hours": [5, 14],
      "text": "Five o'clock start beats the Spine jam by forty minutes. Leave at six and you're staring at red brake lights till Lowside."
    },
    {
      "id": "depot_lorry_2",
      "job": ["Lorry driver"],
      "text": "Four concrete barriers at the yard mouth keep shortcut drivers from cutting across our parking bays."
    },
    {
      "id": "depot_lorry_3",
      "job": ["Lorry driver"],
      "mood": ["warm"],
      "text": "Omni Mart at the Quarry exit's still the only decent cup of tea before Stanehollow."
    },
    {
      "id": "depot_lorry_4",
      "job": ["Lorry driver"],
      "saw": "crime",
      "text": "Hey! Hands off the depot van! That's council freight you're climbing into!"
    },
    {
      "id": "depot_bus_1",
      "job": ["Bus driver"],
      "hours": [6, 15],
      "text": "MRMC's got driverless buses on the Circle now, sure — let's see one of them reverse round a double-parked van in Eastfield."
    },
    {
      "id": "depot_bus_2",
      "job": ["Bus driver"],
      "text": "Half of us still remember the old electric car rails buried under the concrete floor out back."
    },
    {
      "id": "depot_bus_3",
      "job": ["Bus driver"],
      "mood": ["short"],
      "text": "Not on route till I pull out of bay three. Catch it at the shelter down the road."
    },
    {
      "id": "depot_bus_4",
      "job": ["Bus driver"],
      "weather": ["rain", "storm"],
      "text": "Wet leaves on the Plat turn make a twelve-tonne bus slide like a tin tray."
    },
    {
      "id": "depot_mech_1",
      "job": ["Mechanic"],
      "hours": [8, 17],
      "text": "Brick workshop's older than every truck on this yard and still doesn't leak a drop."
    },
    {
      "id": "depot_mech_2",
      "job": ["Mechanic"],
      "text": "Half my week is changing shock absorbers wrecked on the Quarry Road climb."
    },
    {
      "id": "depot_mech_3",
      "job": ["Mechanic"],
      "mood": ["short"],
      "text": "Mind those grease barrels by the west dumpster — slip on that concrete and you're buying your own trousers."
    },
    {
      "id": "depot_mech_4",
      "job": ["Mechanic"],
      "mood": ["warm"],
      "text": "Cream pickup in bay three runs sweet as a watch. Rebuilt that gearbox myself last October."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **PORT ACCORD DEPOT — TRAFFIC & FREIGHT OFFICE** (enamel dark-grey steel plate bolted above the east `1.4 m` door of `office`, paired with white stencilled bay numbers `1`–`6` across the `#45454a` asphalt and a faded municipal crest on the `44 m` olive-grey warehouse gable).
- **Colours (hex)** (strictly matching `mods/base/blocks/depot.json`):
  - Sign plate & yard asphalt: `#45454a` / `#5a5a5e` (charcoal slate)
  - Stencil lettering & bay markings: `#d8d8d0` (road-paint off-white)
  - Office render & workshop brick: `#a39a86` khaki render and `#8a5a48` workshop brick
- **Lettering**: plain utilitarian municipal block capitals stencilled in off-white on dark enamel — built to survive fifty winters of diesel soot rather than catch tourists' eyes.

---

## What a player will try (the What If rule)

1. **Smashing a vehicle through the `5.0 × 1.6 m` south breakable `glass_pane` window of `office` (`[-26, 0, 12]`)**: While the four `400 kg` `car_only` concrete `barrier`s (`z = 30`) block the outer flanks of the yard mouth, a car speeding straight up the wide open centre lane (`x = -10..+26`) can cut hard left into the south office glass (`glass` kind: `shatter`), sending the four-chair break `table` (`30 kg`) and dispatcher `desk`s flying while drivers scatter out the east door.
2. **Turning the wide concrete yard (`50 m` open apron between `warehouse` and `z = 30`) into a high-speed drift & getaway swap yard**: Because three awake vehicles (`sedan`, `pickup`, `van`) sit lined up ready to go and `dumpster` × 2 plus the `44 m` warehouse wall shield the north apron from street sightlines, a player can ditch a smoking car behind the west `dumpster`, hop straight into the tan `van`, and weave cleanly between the `barrier` gaps back onto the street.
3. **Shooting or ramming the twin steel `barrel`s and `crate` pyramid (`z = -6.5`) during a police standoff**: Ducking behind the `400 kg` concrete `barrier`s at the yard entrance or inside the walk-in `office` (`desk`s and `cabinet`s for cover) turns `depot` into a gritty industrial firefight arena where every loose `crate`, `barrel`, and `tire` scatters across the dark asphalt.

Next: staging/gemini/sheet_estate.md.
