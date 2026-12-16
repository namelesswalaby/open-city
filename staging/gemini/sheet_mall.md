# Building Sheet: `mall` (Lakegate Shopping Mall)

## Chosen
- **Block**: `base:mall` (`mods/base/blocks/mall.tscn`, title `"Shopping mall"`, standing at **Lakegate** where Lake Road meets the Collar, `mods/base/lore/city.md` line 80).
- **Models & scene**:
  - `mall_hall.glb` at `(-1, 0, -24)` (`walk_in = true`, `30 × 24 × 8 m` teal-banded `#1f6f78` concourse with a `12 m` glazed front portal carrying pink `#ff4fa0` `MALL` neon ringed in yellow `#ffd23a`, `4.0 × 3.0 m` open glass doorway protected by four steel bollards spaced `1.4 m` apart, skylight strip, built-in `#e0a020` concourse kiosk at local `(8, 1.2, 2)`, `Bench1`/`Bench2`, `ConcourseBin`, shut north fire door, and a `4.0 × 3.0 m` internal passage west into the anchor store).
  - `mall_anchor.glb` at `(-28, 0, -24)` (`walk_in = true`, `24 × 24 × 9 m` blue-banded `#1d4f9c` discount anchor store carrying red `#ff3040` `MART` neon over an `8 m` glass front with `3.0 × 2.8 m` open door and four steel bollards, stocked with `StoreShelf1..7`, `Checkout1..4`, and `Trolley1..3` by the entrance; `Trolley4`/`5` straying out across the car park).
  - `mall_units.glb` at `(27, 0, -21)` (`walk_in = true`, `26 × 18 × 6.5 m` terrace of three walk-in `8.7 m` shop units beneath a `3 m` covered walkway canopy with `WalkwayBin`, each with a `2.0 × 2.6 m` doorway, `UnitCounter1..3`, `UnitShelf1..3`, shut rear service door, and a white-neon-ringed fascia panel: red `#c8382c` west unit, gold `#e0a020` middle unit, green `#2e7d4f` east unit).
  - `mall_yard.glb` at `(27, 0, -36)` (`walk_in = true`, `26 × 12 × 2.4 m` block-walled service yard behind the units with a `6 m` east lorry gate, `1.2 m` concrete loading dock with yellow edge stripe and rubber bumpers, `Dumpster1`/`2`, `Crate1..3`, and `YardBarrel`).
  - **Car park & sign**: 78 painted bays (`Bay1..78`), eight parked cars (`Car1..8`), `Lamp1..6`, kerbside `trolley_bay`, and the `8 m` twin-leg `mall_sign.glb` pylon at `(36, 0, 37)`.
- **Tenants chosen for the three coloured units & kiosk**:
  - Anchor (`MART`, blue `#1d4f9c`): **Lakegate Mart** (independent regional discount department store that predates Mega Mart by six years and still clings to its lease).
  - Concourse kiosk (`#e0a020`): **Key & Heel Bar** (watch batteries, phone glass, spare keys, coffee flasks).
  - Unit 1 (red `#c8382c`, west): **Redway Footwear**; Unit 2 (gold `#e0a020`, middle): **Kettler Electronics & Repair**; Unit 3 (green `#2e7d4f`, east): **Collar Chemist & News**.
- **Currency**: omitted / relative only; no real-world chains, brands, or people.

---

## Why it is here (Star Trek V)

Lakegate Mall opened in 1981 right where Lake Road crosses the Collar, built for Lakegate Park's bungalows and Fairways commuters who wanted free surface parking (`Bay1..78`) instead of fighting Circle traffic. By 2030 Mega Mart and online drop-boxes have gutted half the city's older precincts, yet Lakegate Mall survives because its rents stay low enough for practical trades — a discount mart that still sells winter coats and kettles off physical racks, a key-and-phone kiosk, a shoe shop, an electronics mender, and a chemist — and because retirees from Lakegate Park and teenagers from the bus line treat the skylit concourse (`Bench1`/`2`) as the one dry, warm public square north of the ring where nobody scans your ticket to sit down.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/shops.json` and `mods/base/hours/people.json`):

```json
[
  { "name": "Mall shop assistant", "at": ["base:mall"], "share": 5, "hours": [9, 20] },
  { "name": "Mall kiosk keeper", "at": ["base:mall"], "share": 1, "hours": [9.5, 19.5] },
  { "name": "Mall security", "at": ["base:mall"], "share": 2, "hours": [8.5, 21.5] },
  { "name": "Mall yard receiver", "at": ["base:mall"], "share": 1, "hours": [6.5, 15.5] }
]
```

*(Shop assistants staff `Checkout1..4` inside the `MART` anchor and `UnitCounter1..3` across the three coloured units from 09:00 to 20:00; the kiosk keeper works the `#e0a020` booth inside `mall_hall` cutting keys and replacing cracked phone screens; two uniformed mall guards patrol the concourse, the `4 m` anchor passage, and the 78-bay car park until closing; the yard receiver works `mall_yard` behind the units from 06:30 to 15:30 unloading lorries off the `1.2 m` dock and wrangling `Trolley4`/`5` back from the far end of the asphalt.)*

---

## Who lives here

Nobody lives in `base:mall` (not listed in `mods/base/people/homes.json`). After 21:00 the shop shutters and concourse lights dim, leaving the pink `MALL` portal neon, red `MART` sign, white unit frames, and six car-park lamps (`Lamp1..6`) glowing over an empty stretch of painted asphalt until the early delivery lorry rolls through the `6 m` east gate of `mall_yard` at dawn.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The concourse benches (`Bench1`, `Bench2`) & golden kiosk inside `mall_hall.glb`**
   - **Where**: inside the skylit concourse at `(-9.0, 0.4, -18.0)` (`Bench1`) and `(6.0, 0.4, -32.0)` (`Bench2`, kind `bench`: `wood`, `armful`, seats at `0.45 m` every `0.55 m`), facing the built-in `#e0a020` kiosk (`(7.0, 1.2, -22.0)`) and the open `4 m` blue-banded passage into the anchor store.
   - **When used**: sit (`[E] Sit`) under the skylight out of the rain to watch shoppers drift between `Hall` and `Anchor`, or step up to the kiosk counter to buy a small utility item (spare torch battery, hot coffee cup, or quick coat-pocket snack) without joining the `MART` checkouts.
   - **Before You, After You**: before you arrive mid-afternoon, two retired residents from Lakegate Park sit on `Bench1` sharing a paper bag of pastries while a commuter waits at the kiosk for a cut house key; after you move on, a mall guard strolls past `ConcourseBin`, checks the shut north fire door, and nods at the kiosk keeper.

2. **The five loose shopping trolleys (`Trolley1..5`) & `Checkout1..4` inside `mall_anchor.glb`**
   - **Where**: `Trolley1..3` lined just inside the `MART` entrance (`(-35.0, 0.5, -10.0..-7.8)`), `Trolley4` left stray at `(-15.0, 0.5, 9.0)`, and `Trolley5` abandoned near the south bays at `(24.0, 0.5, 26.0)` (`shopping_trolley`, `light` 12 kg: `kicked`, `carry`, `throw` per `docs/objects.md`), alongside `Checkout1..4` (`counter`, `heavy` 90 kg) and `StoreShelf1..7` (`shelf`, `heavy` 60 kg).
   - **When used**: push, carry, or launch a rolling shopping trolley across the polished `#d6d3cc` floor or straight down the `Bay1..78` car park lanes, or browse `StoreShelf1..7` and step up to `Checkout1..4` to buy everyday provisions and workwear cheaper than Circle prices.
   - **Before You, After You**: before you walk through the `4 m` indoor passage from the concourse, a shopper pushes a clattering trolley past `StoreShelf4` while a clerk restocks `StoreShelf6` along the west wall; after you leave, the yard receiver jogs out to `Bay53` to haul `Trolley5` back toward the kerbside `trolley_bay`.

3. **The rear service yard loading dock & clutter (`mall_yard.glb`, `Crate1..3`, `YardBarrel`, `Dumpster1`/`2`)**
   - **Where**: hidden behind the three coloured shop units at `(27, 0, -36)` inside `2.4 m` concrete-block walls entered through the open `6 m` east lorry gate, featuring a `1.2 m`-high yellow-striped loading dock (`height: waist`, `climb` verb) flanked by `Dumpster1`/`2` (`car_only` 250 kg), `Crate1..3` (`armful` 20 kg), and `YardBarrel` (`armful` 25 kg).
   - **When used**: duck out of sight of Lake Road patrol cars behind the `2.4 m` block walls, climb onto the `1.2 m` dock to vault onto the `Dumpster1` lid or stack `Crate1..3` for a rooftop look across the mall parapet, or pull a van straight through the `6 m` east gate to stash a hot vehicle completely off the main car park.
   - **Before You, After You**: before you round the east corner in the morning, the yard receiver stands on the yellow-striped dock stacking `Crate3` atop `Crate1`–`2` while tapping a clipboard against `YardBarrel`; after you leave, he wheels empty cardboard toward `Dumpster2` and bangs on Unit 2's shut service door to let Kettler know a parcel arrived.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "mall_assist_1",
      "job": ["Mall shop assistant"],
      "text": "Passage to the Mart is straight through the blue arch — save yourself walking out in the wind."
    },
    {
      "id": "mall_assist_2",
      "job": ["Mall shop assistant"],
      "mood": ["warm"],
      "text": "Mega Mart's got twice the aisles down by the Spine, sure, but here you can actually find someone who knows where the fuses are."
    },
    {
      "id": "mall_assist_3",
      "job": ["Mall shop assistant"],
      "weather": ["rain", "storm"],
      "text": "Skylight drips right beside the east bench when the wind blows off Damhead Water. Mind your collar."
    },
    {
      "id": "mall_assist_4",
      "job": ["Mall shop assistant"],
      "mood": ["short"],
      "text": "Checkouts one and two are open. Don't wheel a trolley into the footwear shop — they've just mopped."
    },
    {
      "id": "mall_kiosk_1",
      "job": ["Mall kiosk keeper"],
      "text": "Keys cut in three minutes, phone glass in twenty, and no, I don't disable city transit chips — stop asking."
    },
    {
      "id": "mall_kiosk_2",
      "job": ["Mall kiosk keeper"],
      "hours": [10, 16],
      "text": "Half of Lakegate Park walks three laps of the concourse every morning just to stay off the icy pavements."
    },
    {
      "id": "mall_kiosk_3",
      "job": ["Mall kiosk keeper"],
      "mood": ["warm"],
      "text": "Same pink neon over the front door since eighty-one. They tried changing it to plain white once and nobody recognised the turnoff."
    },
    {
      "id": "mall_kiosk_4",
      "job": ["Mall kiosk keeper"],
      "mood": ["short"],
      "text": "If you're going to lean on my counter, buy a watch strap or keep moving."
    },
    {
      "id": "mall_sec_1",
      "job": ["Mall security"],
      "text": "Bollards out front are steel set a metre deep. Tells you how many people tried driving straight into the concourse."
    },
    {
      "id": "mall_sec_2",
      "job": ["Mall security"],
      "mood": ["short"],
      "text": "No skateboards on the concourse tiles, and keep off the loading dock round back."
    },
    {
      "id": "mall_sec_3",
      "job": ["Mall security"],
      "saw": "crime",
      "text": "Car park cameras caught the whole thing — Port Accord dispatch already has your plates."
    },
    {
      "id": "mall_sec_4",
      "job": ["Mall security"],
      "hours": [17, 22],
      "text": "Shutters drop at eight sharp. After that it's just me, the pink neon, and whoever forgot where they parked in row three."
    },
    {
      "id": "mall_yard_1",
      "job": ["Mall yard receiver"],
      "hours": [6, 15],
      "text": "Six-metre gate in the east wall and drivers still clip the concrete pier twice a month."
    },
    {
      "id": "mall_yard_2",
      "job": ["Mall yard receiver"],
      "text": "Found one of our trolleys halfway down Lake Road yesterday. People push them right past the kerb bay like they grow on trees."
    },
    {
      "id": "mall_yard_3",
      "job": ["Mall yard receiver"],
      "mood": ["short"],
      "text": "Service yard's for deliveries, not shortcuts. Move your motor clear of the yellow dock edge."
    },
    {
      "id": "mall_yard_4",
      "job": ["Mall yard receiver"],
      "mood": ["warm"],
      "text": "Three shops, three colours on the kerb sign — red's shoes, yellow's telly parts, green's chemist. Makes sorting pallets easy."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **MALL** (hot-pink `#ff4fa0` neon tubes inside a `#ffd23a` glowing yellow border mounted on a `#1c1d20` dark panel across the `12 m` teal `#1f6f78` central portal, repeated on both east and west faces of the `8 m` kerb pylon `Sign` at `(36, 0, 37)` above three coloured tenant tiles `#c8382c`, `#e0a020`, `#2e7d4f`), paired with **MART** in red `#ff3040` neon tubes on the anchor store's raised white `#f4f3ee` fascia and three white-neon-ringed `#ffffff` shop boards across `mall_units` (`Redway Footwear`, `Kettler Electronics`, `Collar Chemist`).
- **Colours (hex)** (matching `art/mall.py` & `mall.tscn` `glow.gd`):
  - `MALL` neon tubes: `#ff4fa0` (`Color(1, 0.31, 0.63, 1)`)
  - Border neon: `#ffd23a` (`Color(1, 0.82, 0.23, 1)`)
  - `MART` neon tubes: `#ff3040` (`Color(1, 0.19, 0.25, 1)`)
  - Unit border neon: `#ffffff`
  - Portal & concourse band: `#1f6f78` (1980s mall teal); anchor band: `#1d4f9c` (discount cobalt blue)
  - Unit fascia panels: `#c8382c` (red), `#e0a020` (mustard gold), `#2e7d4f` (chemist green)
- **Lettering**: chunky 1980s squared tubular neon capitals (`0.11 m` stroke) framed in bright contrasting tube boxes so the whole frontage reads as one bright retail strip from the Collar slip road at night.

---

## What a player will try (the What If rule)

1. **Trying to drive a car straight into the `4 m` mall portal (`mall_hall`) or `3 m` `MART` entrance (`mall_anchor`) — versus squeezing a motorbike between the `1.4 m` steel bollards**: Both main entrances are deliberately defended by four `1.0 m`-tall steel bollards (`bollards()`, `1.4 m` apart, `solid=True`), so a car slams squarely into the striped steel posts and crumples its grille right outside the glass; a **motorcycle or dirt bike**, however, threads straight between the bollards through the open `4 m` portal, skids across the concourse past `Bench1`/`2` and the golden kiosk, shoots straight through the `4 m` west internal passage into the `MART`, and bowls through `Trolley1..3` and `Checkout1..4` before bursting back out past the west bollards.
2. **Driving a car into one of the three open `2.0 m` glass shopfronts of `mall_units.glb` (which have NO bollards!)**: Unlike the main hall and anchor, `mall_units` has only a `3 m` posted walkway canopy with wide spacing between the four canopy posts (`uw + 0.25`, `±4.33`, `ue - 0.25`), so a fast car can jump the `0.1 m` walkway paving and smash straight through the `#2a3e4c` glass panes of Unit 1, 2, or 3 (`glass` kind: `shatter`), scattering `UnitCounter1..3` and `UnitShelf1..3` until stopped dead by the solid rear wall (`un + 0.15`).
3. **Starting a shopping-trolley derby across the 78-bay car park (`Trolley1..5`) or hiding a car inside `mall_yard.glb` during a chase**: Ramming `Trolley4` or `Trolley5` at speed sends the `12 kg` steel basket rocketing across `Bay27..78` into `Car1..8`, while swinging wide around the east flank of `mall_units` through the `6 m` lorry gate into `mall_yard` hides a full-size van cleanly behind `2.4 m` concrete block walls beside `Dumpster1`/`2` and the yellow-striped loading dock — buying precious seconds to swap onto foot or climb out onto the dock while patrol cars sweep the main car park out front.

Next: staging/gemini/sheet_mega_mart.md.
