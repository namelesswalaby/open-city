# Design: Stanehollow Large-Animal & Farm Vet Dispensary (`stanehollow_vet`)

## Chosen

- **Town**: Stanehollow (`staging/gemini/sheet_stanehollow_pub.md` through `sheet_stanehollow_farm.md`, Round 1's `design_stanehollow_garage.md`, and Round 2's `design_stanehollow_post_office.md`).
- **Building**: **`stanehollow_vet`** — **Stanehollow Large-Animal & Farm Vet Dispensary**, a compact `8.40 × 7.20 m` single-storey glazed-block-and-clapboard veterinary outpost (`60.48 m²` enclosed shell, `8.40 × 8.80 m` over its `1.60 m` covered front porch) with a galvanized stock-trailer hitch rail, a 2030 chilled outdoor vaccine PIN-locker, a walk-in farm medicine counter, glass cold-storage cabinets, and a stainless sample-testing bench. Chosen as the **smallest** of Round 3's four buildings (`5.15 m` ridge).
- **Access**: Step-free flush entry (`y = 0.04 m` continuous concrete floor and porch apron) through an open `1.20 × 2.25 m` front dispensary door (`+Z`) and an open `1.14 × 2.18 m` rear route-truck loading door (`-Z`), both measured cleanly for the `0.70 × 1.80 m` player.
- **Voice & money**: American Midwest farm-township voice; relative price phrasing only (no currency units).

## Why Stanehollow lacks it (argued from Stanehollow's sheets and Rounds 1–2)

Stanehollow has its roadside tavern (`The Plug and Feather`), feed-and-seed co-op, country church, working farmstead, tractor repair bay (`stanehollow_garage`), and rural post office (`stanehollow_post_office`). Yet in livestock country surrounded by cattle, hog, and sheep pastures, it has **nowhere for animal health**: nowhere at dawn to pick up calving sleeves, cattle ear-tags, electrolytes, or hoof drench, and nowhere to drop off a herd blood tube without driving thirty-five minutes into Oxgate. A small county-road large-animal dispensary closes that gap and explains why stock trailers idle along the verge before sunrise.

## Why it is here (Star Trek V)

Built in 1978 by two retired county extension vets who got tired of meeting frantic herdsmen by flashlight at crossroad gravel turnouts, the clinic is half medicine counter and half resupply locker for two mobile vet trucks that spend ninety percent of the week down mud lanes. The surrounding farms pay an annual herd-retainer assessment to keep the cold cabinets stocked within ten minutes of every barn in the township; a shelf pack of electrolyte boluses here costs the same as the big farm-supply chain in Oxgate and saves an hour of round-trip fuel during spring calving. In 2030, because the vet is usually out in a pasture rather than behind the counter, an insulated six-door stainless chilled PIN-locker bolted under the front porch roof lets farmers punch a four-digit code sent to their truck cab and pull out a cold vaccine pack at five in the morning.

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)` of the enclosed `8.40 × 7.20 m` shell. Front faces `+Z` (County Road); rear route-truck apron faces `-Z`; east is `+X`; west is `-X`.

- **Footprint**: `8.40 m` wide (`x = -4.20 .. +4.20`) × `7.20 m` deep (`z = -3.60 .. +3.60`), plus a `1.60 m` deep covered front porch (`z = +3.60 .. +5.20`) flush at `y = 0.04 m` under a sloped standing-seam metal porch roof on four painted timber posts (`overall 8.40 × 8.80 m`).
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m` for clean seating on road shoulders.
  - Step-free concrete floor & porch slab: `y = 0.00 .. 0.04 m`.
  - Outer walls (`0.26 m` thick): washable buff glazed-block wainscot (`y = 0.00 .. 1.10 m`) topped by sage-grey painted horizontal clapboard (`y = 1.10 .. 3.35 m`), interior clear ceiling `3.20 m`.
  - Pitched gable roof: dark galvanized standing-seam steel (`#465058`), ridge along `X` at `y = 5.15 m`, `0.32 m` eaves overhang, stainless ventilator stack near the rear slope.
- **Doors (all measured for the `0.70 × 1.80 m` player)**:
  - **Front customer door (`+Z`)**: centred at `x = -0.75, z = +3.60`, open `1.20 × 2.25 m` doorway with forest-green painted door leaf swung open inward against the west partition stop.
  - **Rear vet-truck loading door (`-Z`)**: at `x = +1.55, z = -3.60`, open `1.14 × 2.18 m` doorway under a `0.90 m` metal rain hood for loading mobile vet chests.
- **Walkable interior layout (`7.88 × 6.68 m` clear floor)**:
  - **Front customer bay (`x = -3.94 .. +0.45, z = -0.50 .. +3.34`)**:
    - West wall (`x = -3.55`): two-tier painted steel **drench, mineral-block & ear-tag shelving rack** (`2.80 m` long × `1.75 m` high) with orange and blue livestock supply tubs.
    - Open central turning floor (`> 2.30 m` clear width).
  - **Dispensary counter & sample lab (`x = +0.55 .. +3.94, z = -3.34 .. +3.34`)**:
    - Scrubbed maple-top **dispensary counter** at `x = +0.65` (`y = 0.96 m`) with stainless scale tray, receipt clipboard block, and `1.00 m` open clerk pass-through at `z = -0.85`.
    - East wall (`x = +3.50`): **glass-fronted vaccine cold cabinet** (`1.60 × 1.95 m`) and stainless wash sink with gooseneck tap.
    - Rear north bench (`z = -3.05`): **blood-sample centrifuge & microscope bench** (`2.60 m` wide) where morning herd tubes spin before the county courier run.
- **Exterior props (grounded on porch & road edge)**:
  - **2030 Chilled Vaccine PIN-Locker** (`1.36 × 0.56 × 1.68 m` stainless 6-compartment insulated locker with dark keypad bezel and status light) bolted under the east front porch (`x = +2.65, z = +3.92`).
  - **Galvanized Pipe Stock-Trailer Tie & Boot-Scrape Rail** (`2.40 m` wide × `1.02 m` high, heavy `0.08 m` welded pipe with concrete wheel kerb and iron boot scraper) along the west porch apron (`x = -2.45, z = +5.02`).
  - **Blank front fascia `sign_panel`** (`4.80 × 0.54 m`) centred along the porch eave header (`y = 2.88, z = +5.24`) with a green veterinary cross emblem block beside it.

## Three things a player can use

1. **Chilled Outdoor Vaccine PIN-Locker** (`props/vet_pin_locker`, east front porch at `+2.65, 0.04, +3.92`)
   - *When used*: `[E] Test keypad / Open locker` chirps a dry piezo tone and pops an unlatched stainless compartment holding an insulated cold-pack brick; bashing it with a bumper dents the door latch and triggers its low-temperature buzzer.
   - *Before You, After You*: At `05:45` a dairy farmer pulls up in a muddy pickup, taps four digits from his cab screen without taking off his work gloves, tucks a cold blue box under his arm, and pulls out toward the pasture road before the clinic lights even come on.
2. **Sample Centrifuge & Microscope Bench** (`props/vet_lab_bench`, interior north wall at `-1.40, 0.04, -3.05`)
   - *When used*: `[E] Spin sample rack` hums the benchtop rotor for ten seconds up to a steady whistle and clicks the green ready lamp on.
   - *Before You, After You*: Between `11:30` and `13:00` the vet tech unloads rubber-stoppered tubes from an insulated cooler, logs ear-tag numbers into a ledger, and leaves the rack spinning while rinsing boots at the stainless sink.
3. **Galvanized Boot-Scrape & Hitch Rail** (`street/vet_tie_rail`, west porch edge at `-2.45, 0.04, +5.02`)
   - *When used*: `[E] Scrape boots` knocks dried pasture mud off onto the concrete kerb with two sharp iron clanks.
   - *Before You, After You*: Every person walking in from a farm truck pauses one beat at the west post to scrape both heels clean before stepping onto the scrubbed concrete floor—nobody wants the vet tech pointing at the mop bucket.

## Sign & colours

- **Sign (`sign_panel`)**: `STANEHOLLOW VET CLINIC` (forest green `#244d39`, warm cream panel `#f1ede1`, brushed stainless trim `#9ba3aa`).
- **Palette**: Glazed buff block `#c7bfa8`, sage-grey clapboard `#b8c0b4`, standing-seam dark steel `#465058`, porch forest trim `#244d39`, stainless locker `#9ba3aa`, maple counter `#8c6843`, supply-tub orange `#c96a2b`.

Next: `staging/gemini/stanehollow_vet.py`.
