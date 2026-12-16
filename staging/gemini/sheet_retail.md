# Redcrest Retail Park (`base:retail`)

## Chosen

- **Block**: `mods/base/blocks/retail.json` (`base:retail`, `"Retail Park"`). Built as a classic single-shed edge-of-town superstore: a **`70 × 7 × 31 m`** walk-in cream-panel **`store`** (`#d6d2c6`) crowned by a `30 m` brick-red **`fascia`** (`#b5452f`) and cream name panel (`#e9e4d4`), fronted by a `6.0 × 3.0 m` open doorway and two massive `16 × 2.4 m` plate-glass windows. Inside, fifteen tall aisle `shelf` racks fill the main floor beside three checkout `counter`s and a west waiting `bench`, separated by an interior partition wall (`z = -11.5`, two `2.0 × 2.4 m` double doors) from a twin-bay rear stockroom (five `crate`s, two `barrel`s, two back shelves) that opens north onto a `12 × 1.1 × 5 m` concrete **`loading_dock`** and `dumpster`. Out front sit thirty painted parking bays, nine awake vehicles (seven sedans, one pickup, one van), a `12 m` corner **`pylon`** with red `pylon_sign`, two covered trolley shelters (`trolleys_w` and `trolleys_e`) holding six live `base:shopping_trolley`s (one abandoned loose in the aisle at `[9, 12.2]`), two kerbside `base:ticket_machine`s, two cones, a barrier, and two trash cans.
- **Name**: **Redcrest Retail Park** (matching the `#b5452f` brick-red fascia and corner totem — Port Accord's everyday DIY, housewares, and bulk-groceries shed, separate from Megacorp's Mega Mart and Omni Mart).
- **Jobs**: `mods/base/people/jobs.json` already assigns **Shop assistant** (`[8, 18]`) to `base:retail`. That row is kept verbatim alongside an optional **Stockroom receiver** (`[6, 15]`) for the north loading dock and partitioned backroom.
- **No currency units**: Parking fees, bulk packs, and trolley deposits use relative phrasing only.

---

## Why it is here (Star Trek V)

Port Accord's old shop rows (`base:shops`) have narrow kerbs, steep rents, and nowhere to park a pickup when you need six bags of plaster, a flat-pack bookcase, and a crate of washing powder. When the ring road opened around Eastfield and Lakegate, developers poured a flat tarmac slab, bolted up a `70 × 31 m` insulated steel shed with a rear loading dock high enough for articulated lorries, and marked out thirty wide bays with a yellow centreline.

Unlike Mega Mart's giant corporate hangar, Redcrest is the workaday retail park every district gets: fifteen long shelving aisles for household goods, paint tins, garden hose, and bulk groceries; three manned checkouts next to the east glass (plus self-scan lanes that jam every third customer); and two `ticket_machine`s along the front walkway because commuters started using the free bays as a park-and-ride for the city buses. Behind the back wall, two double doors open straight into the split warehouse bays where morning deliveries come off the `1.1 m` north dock.

---

## Who works here

Exact `mods/base/people/jobs.json` schema. The first row is canonical in `jobs.json`; the second is an optional addition for the rear dock and partitioned stockroom:

```json
[
  { "name": "Shop assistant", "at": ["base:shops", "base:retail", "base:stanehollow_shops"], "share": 10, "hours": [8, 18] },
  { "name": "Stockroom receiver", "at": ["base:retail", "base:warehouses"], "share": 2, "hours": [6, 15] }
]
```

- **Shop assistant** (`08:00–18:00`): Works the three east `counter`s, restocks the fifteen main-floor `shelf` racks from roll cages, clears price-check flags, and walks the front tarmac twice a day rounding up loose `shopping_trolley`s abandoned outside the two covered shelters.
- **Stockroom receiver** (`06:00–15:00`): Works the `4.0 × 3.2 m` north loading bay and concrete `loading_dock`, checking pallet `crate`s and chemical `barrel`s into the two backroom halves before wheeling stock through the twin `2.0 × 2.4 m` interior doors onto the shop floor.

---

## Who lives here

Nobody lives at the retail park. `base:retail` is not listed in `mods/base/people/homes.json` (`0` residents). After the shutters drop, the thirty bays stay empty except for the occasional learner driver practising reverse parks under the six forecourt lamps.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live entities inside `mods/base/blocks/retail.json`:

1. **The six shopping trolleys (`base:shopping_trolley` × 6, medium — push/roll/ram)**
   - **What they are**: Three nested trolleys under `trolleys_w`, two under `trolleys_e`, and one loose stray abandoned right in the car park lane at `[9, 12.2]`.
   - **Use**: Shove across the tarmac into parked bumpers, push straight through the `6.0 × 3.0 m` open store entrance down all fifteen shelving aisles, or line up six abreast across the yellow centreline to build a rolling roadblock.
   - **Before You, After You**: Shoppers clip trolleys back into the west and east shelters — except the lazy ones who abandon one halfway to their car. If the player scatters all six down the kerb or into the rear loading bay, an assistant trudges out with a strap to haul them back under the shelters before closing.

2. **The stockroom crates and barrels (`base:crate` × 5, `base:barrel` × 2, medium — carry/stack/roll)**
   - **What they are**: Delivery crates and heavy drums stacked inside the partitioned north stockroom behind the `z = -11.5` wall, right inside the `4.0 × 3.2 m` rear loading door.
   - **Use**: Slip in through the unlocked `loading_dock` without ever crossing the front car park, grab crates to stack against the `7 m` back wall or jam both `2.0 × 2.4 m` interior swing doors, or roll the two `barrel`s straight out through the shop aisles toward the three checkout counters.
   - **Before You, After You**: Morning lorries unload onto the concrete dock at 06:30 and receivers stack incoming boxes by the east back door. Carry them out into the main aisles and staff assume a pallet fell off a pump truck.

3. **The nine parked customer vehicles (`base:sedan` × 7, `base:pickup` × 1, `base:van` × 1 — enter/drive)**
   - **What they are**: Nine awake vehicles dotted across the thirty white-lined bays (`z = 15` and `z = 31`), including a rust-orange pickup and matching trade van.
   - **Use**: Hop straight into a car parked ten paces from the `6 m` store entrance — wide enough to drive a sedan or van clean inside the `70 × 31 m` retail shed without even breaking glass.
   - **Before You, After You**: Shoppers trickle in and out all day, feeding the two kerbside `ticket_machine`s when they stay past the free window. Pinch a vehicle out of the bays and the owner comes out pushing a trolley to an empty rectangle of asphalt.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, tuned to Port Accord retail life and the One Note Different rule (electronic shelf-price labels flickering mid-shift, plate-camera car park time limits, automated stock-count drones on night sweep, tap-to-unlock trolley shelters):

```json
{
  "about": "Lines for staff at Redcrest Retail Park (base:retail).",
  "lines": [
    {
      "id": "retail_assistant_01",
      "job": "Shop assistant",
      "text": "The little e-ink price tags on aisle three blinked twice before lunch and now half the tins are a different price than the till thinks."
    },
    {
      "id": "retail_assistant_02",
      "job": "Shop assistant",
      "text": "People still leave a trolley dead in the middle of the east lane even though the shelter's four paces away."
    },
    {
      "id": "retail_assistant_03",
      "job": "Shop assistant",
      "text": "Remember to punch your plate into one of the kerb machines if you're over two hours — the camera on the red pylon doesn't take excuses."
    },
    {
      "id": "retail_assistant_04",
      "job": "Shop assistant",
      "text": "Mega Mart's bigger and louder, sure, but at least here you can find a paintbrush without walking half a kilometre."
    },
    {
      "id": "retail_receiver_01",
      "job": "Stockroom receiver",
      "text": "Keep out from behind the back wall unless you're wearing steel toes — the morning cage off the north dock moves faster than it looks."
    },
    {
      "id": "retail_receiver_02",
      "job": "Stockroom receiver",
      "text": "Head office runs an inventory drone down the aisles after we lock up, and it still misses the three crates stacked right under the back shelf."
    },
    {
      "id": "retail_receiver_03",
      "job": "Stockroom receiver",
      "text": "Both backroom doors stay unlatched during delivery hours; half the time a lost customer wanders straight through thinking it's the toilets."
    },
    {
      "id": "retail_receiver_04",
      "job": "Stockroom receiver",
      "text": "Empty pallets go beside the east dumpster, not leaned against the dock — the haulage driver from the Yards already clipped one this morning."
    }
  ]
}
```

---

## Its sign

- **Main fascia (`fascia` `30 × 2.2 m` + `fascia_name` `16 × 1.2 m`)**: Deep brick-red steel fascia `#b5452f` framing an inset warm-cream illuminated lightbox `#e9e4d4` with heavy charcoal sans-serif lettering `#26282c`:
  - **`REDCREST · HOME, HARDWARE & GROCERY`**
- **Roadside corner totem (`pylon_sign` atop the `9 m` silver steel post at `[36, 36]`)**: Matching brick-red double-sided cabinet `#b5452f` with white block capitals **`REDCREST RETAIL PARK`** and a lower strip reading **`2 HR FREE PARKING · ENTER PLATE AT MACHINE`**.

---

## What a player will try (the What If rule)

1. **Drive the rust-orange `pickup` straight through the `6.0 × 3.0 m` open front doorway and plough down all five rows of shelving (`15` racks) before exiting out the `4.0 × 3.2 m` rear loading dock.**
   - *What happens*: Because the front door is `6 m` wide and `3 m` tall with no sill, any sedan, pickup, or van drives cleanly inside; clipping the fifteen shelving racks creates a massive indoor domino collapse, though the `2.0 m` interior stockroom doors force a vehicle to either punch back out the `16 m` south plate-glass windows or squeeze sideways after flattening the checkout counters.

2. **Hook or push a `base:shopping_trolley` into the front bumper of a speeding van to launch trolleys across all thirty parking bays.**
   - *What happens*: The six trolleys bounce off steel shelter posts (`trolleys_w` / `trolleys_e`), ricochet off the nine awake parked cars, and turn the flat retail tarmac into a high-speed bowling alley right in front of the `16 m` store windows.

3. **Back a van right up to the `1.1 m` north `loading_dock` and empty the entire rear stockroom (`5` crates and `2` barrels) onto the back road.**
   - *What happens*: The rear dock sits completely out of sight of the front car park and checkout counters, letting a player stage a full silent warehouse heist (or build a crate barricade across the dock) before the stockroom receiver even checks the north bay door.

Next: staging/gemini/sheet_shops.md.
