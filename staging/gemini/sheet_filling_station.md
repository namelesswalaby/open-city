# Goldline Filling Station & Forecourt (`base:filling_station`)

## Chosen

- **Block**: `mods/base/blocks/filling_station.json` (`base:filling_station`, `"Filling Station"`). Built as a four-part roadside motor block: a walk-in **`shop`** (`20 × 3.8 × 11 m`, gold `#c9a23a` fascia, `2.6 × 2.4 m` south door, two `5.0 × 1.7 m` glass windows, counter, three shelf racks, two fridges, crate) under the rear edge of a `36 × 13 m` cream-and-gold canopy spanning eight alternating cream and red fuel pumps (`pump_0..7`) and an `8 m` `price_sign` pylon; a rear grey-sheet **`workshop`** (`[-30, -24]` with three loose tyres and an oil barrel); a **`car_wash`** tunnel (`[10, -22]` marked with a traffic cone); and an eastern **used-car lot** (`sales_hut` at `[30, -4]`, red `sale_banner` at `[26, 4.2, 36]`, twelve painted bays holding seven awake vehicles alongside two more vehicles parked at the pumps — nine live vehicles on one block).
- **Name**: **Goldline Fuels & Forecourt** (matching the `#c9a23a` gold fascia and cream-and-gold canopy, with the adjoining east lot trading as **Forecourt Motors**). Reusable across Port Accord's arterial roads — the Spine, the Cutting approaches, and the Northcar and Eastfield ring junctions.
- **Jobs**: `mods/base/people/jobs.json` already assigns **Mechanic** (`[8, 17]`) and **Pump attendant** (`[14, 22]`) to `base:filling_station`. This sheet keeps both verbatim and adds an optional **Forecourt salesperson** (`[9, 18]`) for the east `sales_hut` and twelve-bay used-car pitch.
- **No currency units**: Fuel prices, trade-ins, and repair quotes use relative phrasing only.

---

## Why it is here (Star Trek V)

Port Accord runs on wheels: lorries hammering down the Spine from the Yards, delivery vans looping out to Eastfield and Lakegate, commuters beating the ring road before shift change. A pure petrol-only forecourt stopped paying its rates once half the city's fleets switched to hybrids and fast-charge bays, so the leaseholder squeezed four trades onto one tarmac apron.

The canopy and eight pumps keep the morning lorry and commuter rush moving (half the bays carry rapid-charge cables clipped alongside the old petrol nozzles). The `20 × 11 m` kiosk shop sells screenwash, lukewarm pasties, cold drinks out of two hum-box fridges, and prepaid dash-cam cards. Out back, the corrugated `workshop` patches punctures and swaps brake pads for taxis and trade vans, while the `car_wash` next door rinses quarry dust off collar-road pickups. On the east third of the plot, where an old oil-tanker bay used to sit, a chain-link-free tarmac strip with a red `sale_banner` and a one-room `sales_hut` turns over part-exchange sedans and vans — the kind of cars that look straight from ten paces and rattle at forty.

---

## Who works here

Exact `mods/base/people/jobs.json` schema. The first two rows are canonical in `jobs.json`; the third is an optional addition for the east used-car pitch:

```json
[
  { "name": "Mechanic", "at": ["base:filling_station", "base:depot"], "share": 2, "hours": [8, 17] },
  { "name": "Pump attendant", "at": ["base:filling_station"], "share": 1, "hours": [14, 22] },
  { "name": "Forecourt salesperson", "at": ["base:filling_station", "base:car_dealer"], "share": 1, "hours": [9, 18] }
]
```

- **Mechanic** (`08:00–17:00`): Works the rear `workshop` bay, rolling loose `tire`s across the apron, topping up waste-oil `barrel`s, resetting fault codes on Borg saloons and fleet vans, and clearing jammed rollers in the `car_wash`.
- **Pump attendant** (`14:00–22:00`): Runs the kiosk `counter` through the afternoon rush and evening dark — authorizing pumps after plate-recognition scans, restocking the two `fridge`s from the stock `crate`, emptying the forecourt `trash_can`s, and chasing off kids hanging around the pylon.
- **Forecourt salesperson** (`09:00–18:00`): Operates out of the east `sales_hut`, moving the seven used cars between the twelve painted bays so the cleanest bonnets sit closest to the road under the red `sale_banner`.

---

## Who lives here

Nobody lives on the forecourt. `base:filling_station` is not listed in `mods/base/people/homes.json` (`0` residents). Every worker commutes in from nearby estates, terraces, or bungalows.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and props placed in `mods/base/blocks/filling_station.json`:

1. **The workshop tyres (`base:tire` × 3, medium — carry/roll/throw)**
   - **What they are**: Three loose vehicle tyres stacked outside the rear `workshop` at `[-30, -24]` beside the waste-oil `barrel`.
   - **Use**: Pick up and roll across the forecourt tarmac into the pump lanes, chuck at a passing driver's bumper, or stack in front of the `car_wash` mouth to build a rubber chicane.
   - **Before You, After You**: The mechanic pulls worn tyres off trade vans and stacks them behind the bay for Friday's casing lorry. If the player rolls them onto the canopy apron or into the kiosk doorway, the pump attendant sighs and heaves them back behind the workshop before the morning inspection.

2. **The kiosk fridges and stock crate (`base:fridge` × 2 heavy, `base:crate` medium — rummage/push/carry)**
   - **What they are**: Two upright chilled-drinks cabinets and a wooden delivery `crate` inside the `20 × 11 m` walk-in `shop`, opposite the checkout `counter` and three `shelf` racks.
   - **Use**: Carry the stock `crate` straight out the `2.6 × 2.4 m` south door as a portable step or roadblock, or shove a heavy `fridge` across the counter gap to jam the kiosk interior.
   - **Before You, After You**: Early deliveries leave the crate beside the shelves for the afternoon attendant to unpack into the fridges. If the player makes off with the crate or drags a fridge through the glass window, the next day's morning delivery leaves a fresh crate by the counter and the attendant complains to anybody filling up.

3. **The nine awake vehicles across the pumps and east lot (`base:sedan`, `base:van`, `base:pickup` — enter/drive)**
   - **What they are**: Two vehicles paused under the canopy at `pump_0..7` plus seven awake part-exchange cars lined across the twelve painted bays beside the east `sales_hut`.
   - **Use**: Open a door and drive off — either pinching a customer's warmed-up saloon right off the pump island or taking a "test drive" out of the east lot straight under the red `sale_banner`.
   - **Before You, After You**: Commuters cycle through the pumps while the salesperson shuffles the east pitch to hide rust patches from the street angle. Take a car off the lot and the automatic plate camera on the canopy logs the exit before the attendant even reaches the counter button.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, tuned to Port Accord's roads and the One Note Different rule (automated plate-check pre-auth on pumps, hybrid charge queues, AI-scored MOT diagnostics, digital price pylons):

```json
{
  "about": "Lines for staff at Goldline Filling Station & Forecourt (base:filling_station).",
  "lines": [
    {
      "id": "filling_mechanic_01",
      "job": "Mechanic",
      "text": "Half the vans off the Yards come in with a warning light taped over and a scanner refusing to clear the lock."
    },
    {
      "id": "filling_mechanic_02",
      "job": "Mechanic",
      "text": "Don't mind the cone by the car wash — the optical brush arm still thinks every white pickup has a roof rack."
    },
    {
      "id": "filling_mechanic_03",
      "job": "Mechanic",
      "text": "Used to change exhausts all day; now half my afternoon is drying out cheap charge ports full of Ditch road grit."
    },
    {
      "id": "filling_mechanic_04",
      "job": "Mechanic",
      "text": "Keep your hands off the scrap tyres by the barrel unless you're hauling them — the casing lorry charges us by the stack."
    },
    {
      "id": "filling_attendant_01",
      "job": "Pump attendant",
      "text": "The canopy camera checks your plate before the nozzle unlocks, so mud on the back bumper just keeps us both stood here."
    },
    {
      "id": "filling_attendant_02",
      "job": "Pump attendant",
      "text": "Price pylon updates straight from head office three times a day; don't look at me, I only wipe the counter."
    },
    {
      "id": "filling_attendant_03",
      "job": "Pump attendant",
      "text": "Pumps one to four are petrol and diesel, five to eight have the fast leads — and people still park sideways across both."
    },
    {
      "id": "filling_attendant_04",
      "job": "Pump attendant",
      "text": "Everything in the tall fridge costs twice what it does in town, and people still buy three at nine o'clock at night."
    },
    {
      "id": "filling_sales_01",
      "job": "Forecourt salesperson",
      "text": "Seven runners on the east pitch today, every one of them cleared the emissions node on the Spine last week."
    },
    {
      "id": "filling_sales_02",
      "job": "Forecourt salesperson",
      "text": "Keys stay on the peg in the hut — if somebody drives straight under the red banner without asking, the tracker wakes up at the ring road."
    },
    {
      "id": "filling_sales_03",
      "job": "Forecourt salesperson",
      "text": "Taller lot over at Tallis Motors gives you a paper cup of coffee; we give you four decent tyres and a working heater."
    },
    {
      "id": "filling_sales_04",
      "job": "Forecourt salesperson",
      "text": "The cream saloon in bay four belonged to a retired council clerk — never saw more than thirty outside the Plat."
    }
  ]
}
```

---

## Its sign

- **Shop fascia & canopy edge**: Deep gold fascia band `#c9a23a` across the `20 m` kiosk front and matching cream `#e4dfd0` and gold canopy rim over the eight pump islands.
- **Roadside pylon (`price_sign`, 8 m tall)**: Dark charcoal totem `#26282c` crowned by a gold `#c9a23a` lozenge reading **`GOLDLINE`** in bold dark sans-serif capitals, with glowing amber and red LED strips beneath for Unleaded, Diesel, and Rapid Charge, and a lower cream panel reading **`SHOP · WORKSHOP · CAR WASH`**.
- **East lot banner (`sale_banner`)**: Bright brick-red `#b53830` overhead sign suspended across the used-car frontage reading **`FORECOURT MOTORS · PART EXCHANGE WELCOME`** in bold white condensed capitals.

---

## What a player will try (the What If rule)

1. **Drive a stolen east-lot saloon at speed straight through the `car_wash` tunnel, round the rear `workshop`, and through the `5.0 × 1.7 m` shop windows.**
   - *What happens*: The cone at the `car_wash` flies thirty metres down the apron, the workshop tyres scatter like skittles across the rear lane, and punching straight through the south kiosk glass turns the `20 × 11 m` shop into an indoor shortcut — sending all three `shelf` racks, the `crate`, and the checkout `counter` sliding into the back wall while the attendant dives behind the fridges.

2. **Block every single pump lane with the seven used cars from the east pitch.**
   - *What happens*: Moving all seven awake cars off the twelve east bays and parking them bumper-to-bumper across `pump_0..7` shuts down the entire `36 × 13 m` canopy. Drivers trying to top up back up onto the kerb honking, the salesperson runs across the tarmac waving a clipboard, and the block instantly looks like a multi-car pileup under fluorescent lights.

3. **Ramp or reverse a pickup into the `price_sign` pylon and pump islands to see what goes up.**
   - *What happens*: Clipping the alternating cream and red pumps under the canopy triggers dramatic sparks, fuel-shutoff alarms, and an immediate scramble off the forecourt by staff and bystanders — while the sturdy steel canopy pillars force any careless driver into an abrupt pinball ricochet across the tarmac.

Next: staging/gemini/sheet_hangars.md.
