# Design: Damhead Reservoir Fire & Water-Rescue Station (`damhead_rescue_house`)

## Chosen

- **Town**: Damhead (`staging/gemini/town_damhead.md`, `docs/towns/damhead.md`, plus `design_damhead_store.md`, `design_damhead_tavern.md`, and `design_damhead_water_office.md`).
- **Building**: **`damhead_rescue_house`** — **Damhead Lake & Hillside Rescue Station**, a compact `9.0 × 8.0 m` single-bay gritstone-and-cedar volunteer fire & reservoir water-rescue hall (`72 m²`, `5.85 m` ridge with steel radio mast reaching `8.20 m`). Second smallest of this round's four buildings.
- **Access**: Completely step-free flush concrete apron (`y = 0.04 m`) through BOTH the wide open `3.60 × 3.30 m` apparatus/rescue-boat bay doorway (`+Z`) and the `1.20 × 2.25 m` pedestrian crew watch-room door (`+Z`), plus an open `1.15 × 2.15 m` flush rear gear-yard door on `-Z` (measured cleanly for the `0.70 × 1.80 m` player).
- **Voice & money**: Plain working lakeside-volunteer voice bridging Old Damhead and Lake Road; relative price phrasing only (no currency units).

---

## Why Damhead lacks it (argued from `town_damhead.md` and prior rounds)

Damhead now has its bakery, inn, terrace restaurant, boathouse, spa, realty office, outlet, hillside homes, general store (`damhead_store`), local tavern (`damhead_tavern`), and Works Board gauge house (`damhead_water_office`). Yet `staging/gemini/town_damhead.md` reveals a glaring real-world hazard hanging over the hillside town:

> *"driving forty minutes back down Lake Road... Every sunny Saturday, city saloons clog the nine-metre tar crest of the dam... Penthouse committee emails about wood-smoke drifting uphill from the terraced villa's west chimney... while tourists treat the shoreline like a beach."* (`town_damhead.md`)

Sitting forty minutes up a winding lakeside road from Port Accord, Damhead has **zero local fire or water-rescue station**. When a cedar villa's chimney flue ignites in November or a weekend guest overturns a hired skiff in cold reservoir squalls, waiting forty minutes behind Saturday traffic on Lake Road is unworkable. A compact, understated stone-and-cedar one-bay volunteer rescue house — paid for jointly by the county fire levy and the Works Board to protect the dam and hillside homes — fills that missing civic anchor.

---

## Why it is here (Star Trek V)

Built in 1986 out of gritstone wainscot and stained western red cedar so the hillside zoning board would not complain about an ugly metal shed spoiling the reservoir view, the station houses a compact brush/rescue pumper or an electric-outboard inflatable rescue boat on a road trailer (no petrol motors are allowed on the drinking reservoir). Its volunteer crew are the same Old Damhead boatmen, water engineers, and bakehouse hands who already know every cove and narrow driveway above the 1913 waterline, funded by a modest hillside fire-district levy that Watermark Court's condo board grumbles about until the first chimney alarm sounds.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Lake Road / Upper Street apron, `-Y` in Blender); rear faces `-Z` (drying rack & gear yard, `+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `9.00 m` wide (`x = -4.50 .. +4.50`) × `8.00 m` deep (`z = -4.00 .. +4.00`), plus a `1.80 m` concrete apparatus apron in front (`+Z`, `z = +4.00 .. +5.80`).
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free brushed concrete apparatus bay & crew floor).
  - Outer walls: `0.30 m` thick — coursed gritstone lower wainscot (`y = 0.00 .. 1.35 m`), horizontal warm-cedar timber siding above (`1.35 .. 4.10 m`), deep-charcoal standing-seam gable roof (`y = 4.10 .. 5.85 m` ridge) with a slim galvanized VHF lake-rescue radio mast rising cleanly on the east gable (`y = 8.20 m`).
- **Doors (measured for vehicles & the `0.70 × 1.80 m` player)**:
  - **West Apparatus / Rescue-Boat Bay (`+Z`)**: centred at `x = -1.65, z = +4.00`, wide open `3.60 × 3.30 m` drive-in bay (Borg 220 & boat trailer clear easily) with stowed bright-red overhead sectional door panel hanging inside the ceiling, flanked by two yellow steel crash bollards and twin amber/red wall warning beacons.
  - **East Crew Watch-Room Door (`+Z`)**: centred at `x = +2.65, z = +4.00`, open `1.20 × 2.25 m` red steel personnel door under a pitched cedar rain eyebrow.
  - **Rear Gear-Yard Door (`-Z`)**: at `x = +2.65, z = -4.00`, open `1.15 × 2.15 m` flush rear exit door straight through the crew wing.
- **Walkable interior layout (`8.40 × 7.40 m` clear floor)**:
  - **West Apparatus & Boat-Rescue Bay (`x = -4.20 .. +0.75, z = -3.70 .. +3.70`)**: open drive-in concrete floor with painted yellow wheel-guide lines, wall-mounted bright-orange lifebuoy rings & coiled rescue throw-lines along the west wall, and a wall rack of red fire extinguishers & electric-trolling battery chargers along the north wall.
  - **East Crew Watch-Room & Turnout Wall (`x = +0.95 .. +4.20, z = -3.70 .. +3.70`, separated by a partial waist-high counter/partition with wide open `2.0 m` pass-through)**: six open steel turnout lockers stocked with yellow helmets & orange PFD lifejackets, compact VHF dispatch radio desk with reservoir sector map, and a stainless coffee pot.
- **Exterior props & signs (`sign_panel`)**:
  - Prominent blank station fascia **`sign_panel`** (`4.60 × 0.52 m`) mounted cleanly above the apparatus bay door (`y = 3.68, z = +4.08`).
  - Exterior wall-mounted **water-temperature & squall-flag notice board (`sign_panel`, `0.90 × 0.70 m`)** beside the east crew door (`x = +3.75, z = +4.06`).

---

## Three things a player can use

1. **VHF Dispatch Radio Desk** (`props/radio_desk`, east watch-room at `+3.15, 0.86, +0.40`)
   - *When used*: `[E] Key Mic` crackles with a brief VHF squelch and flashes the twin amber warning beacons outside the bay door for `5 s`.
   - *Before You, After You*: On weekday evenings and Saturday mornings, an Old Damhead volunteer checks battery voltages on the north rack and logs the reservoir wind reading at this desk.
2. **Orange Rescue Lifebuoy Rack** (`props/lifebuoy`, west apparatus wall at `-4.05, 1.45, +0.60`)
   - *When used*: `[E] Pick up` (`heft: "light"`, `throw` verb) lets the player carry or hurl a bright orange cork-and-vinyl ring buoy out onto the apron or down toward the water.
   - *Before You, After You*: After squally afternoons, the slipway hand from `Damhead Boathouse` drops wet throw-bags here to dry over the rear rack.
3. **Front Apron Gear Bench** (`street/bench`, front-east apron at `+2.65, 0.04, +4.55` clear of door)
   - *When used*: `[E] Sit` looks out across Upper Street / Lake Road beside the red apparatus bay.
   - *Before You, After You*: Off-duty volunteers pull on rubber boots and drink thermoses here during Saturday morning equipment checks.

---

## Sign & colours

- **Sign (`sign_panel`)**: `DAMHEAD FIRE & WATER RESCUE · STA. 2` (blank cream fascia `sign_panel` `#f0ece0`, rescue crimson `#b8322a`, warm western red cedar `#9c643c`).
- **Palette**: Coursed gritstone `#8b8476`, warm cedar siding `#9c643c`, charcoal standing-seam roof `#3b4046`, rescue crimson `#b8322a`, rescue orange PFD/buoy `#e06524`, safety yellow `#dfb128`, concrete `#aba79f`, dark steel `#32373d`, glass `#314652`, blank `sign_panel` `#f0ece0`.

Next: `staging/gemini/damhead_rescue_house.py`.
