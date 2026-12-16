# Design: Stanehollow Old Hole Garage (`stanehollow_garage`)

## Chosen

- **Town**: Stanehollow (`mods/base/lore/city.md`, `sheet_stanehollow_pub.md` through `sheet_stanehollow_farm.md`), sited at the lower edge of Station Street where the quarry lane meets the worked-out pit track.
- **Building**: **`stanehollow_garage`** — **Old Hole Forge & Motors**, a compact `11.0 × 9.0 m` quarry-stone single-bay motor repair shed, tyre shop, parts office, and single-pump roadside diesel/charge island. Chosen as the second smallest of the four "next buildings" (`11.0 × 9.0 m` footprint, `5.40 m` ridge).
- **Access**: Flush grade-level entry across both the `4.20 × 3.40 m` open drive-in workshop bay (`+Z`) and the `1.20 × 2.25 m` front office door (`+Z`), plus a flush `1.10 × 2.20 m` rear yard door (`-Z`) — step-free for the `0.70 × 1.80 m` player and wide enough for a full-size **Borg 220** pickup.
- **No currency units**: Labour rates, tyre swaps, and fuel fills use relative phrasing only.

---

## Why Stanehollow lacks it (argued from `mods/base/lore/city.md` and the Stanehollow sheets)

Every Stanehollow sheet — `Plug and Feather` (pub), `Stanehollow Co-op`, `Stanehollow Post Office`, `Stanehollow Chapel`, `Stone Row`, and `Stone Farm` — describes a hard-working stone town built around heavy vehicles: quarry lorries hauling dressed blocks, hill-farm pickups bouncing over limestone ruts, and locals running battered saloons round the dirt track in the worked-out pit. More than that, `mods/base/lore/city.md` ("Borg: carts, lorries, pickups") roots Port Accord's flagship vehicle maker directly in this village:

> *"In 1908 he set up a forge by the Old Hole and made the quarry's tubs, carts and wagons, iron-banded and over-built... When the stone went by road he built lorries for it, the first in 1934, and the quarry's stone went to the city on Borgs for forty years."*

Yet Stanehollow currently has **no garage, no mechanic, and no fuel pump**. Anyone who snaps a leaf spring on the quarry lane or shreds a tyre on the dirt track has to limp all the way down Quarry Road to Omni Mart or Port Accord. Building **`stanehollow_garage`** in Sven Borg's old stone forge shed gives the town its missing workshop, ties directly into the Borg lore, and puts a live drive-in bay right beside the quarry road.

---

## Why it is here (Star Trek V)

When Borg Motors outgrew the hillside and moved its assembly sheds closer to Port Accord in the 1930s, the original `11 × 9 m` gritstone smithy beside the Old Hole stayed standing because nobody bothers tearing down thirty-four-centimetre Stanehollow stone walls. A retired quarry fitter knocked a `4.20 m` square bay out of the west front in 1954, hung a steel roller shutter under a rolled-iron lintel, and kept the old brick-and-stone forge flue standing on the west wall to vent a waste-oil stove.

Today, the east half holds a plain parts counter and shelf rack where hill farmers buy fan belts, grease cartridges, and inner tubes, while the west bay fits one full-size Borg 220 pickup with room to swing a breaker bar on both sides. Out front on a low concrete island stand one weathered diesel pump and a 2030 heavy-duty fast-charge pedestal bolted alongside it — the village's only place to top up without driving down off the hill.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Station Street / Quarry Road, `-Y` in Blender); rear yard faces `-Z` (`+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `11.00 m` wide (`x = -5.50 .. +5.50`) × `9.00 m` deep (`z = -4.50 .. +4.50`), plus a standalone low-kerb fuel & charge island (`2.20 × 0.90 × 0.14 m`) centred at `(x = +3.30, z = +5.90)` clear of the `4.20 m` west drive-in bay approach.
- **Heights**:
  - Concrete workshop floor slab: `y = 0.00 .. 0.04 m` (flush drive-in threshold).
  - Outer walls: `0.34 m` thick grey Stanehollow quarry stone (`#8c8e8a`) over a `0.65 m` darker dressed plinth (`#5e605d`), eaves at `y = 3.90 m`, interior ceiling height `3.60 m`.
  - Pitched corrugated-iron roof: weathered industrial steel grey (`#4a4f55`), gable ends east and west (`±X`), east-west ridge at `y = 5.40 m`, `0.30 m` overhangs all round, and a stone-and-brick forge chimney (`0.96 × 0.96 m`) rising flush on the west gable to `y = 6.20 m`.
  - Footing skirt: extends `0.55 m` below grade (`y = -0.55 .. 0.00 m`) for Stanehollow's hillside grades.
- **Walkable interior layout (`10.32 × 8.32 m` clear floor)**:
  - **West repair bay (`x = -5.16 .. +0.60, z = -4.16 .. +4.16`)**:
    - Clear drive-in width `5.76 m` × depth `8.32 m`, completely unobstructed behind the `4.20 × 3.40 m` open bay door (`x = -2.20`, spanning `-4.30 .. -0.10`), easily taking a `base:pickup` (`2.1 m` wide × `5.2 m` long) or `base:sedan`.
    - Along the west stone wall (`x = -4.80`): heavy steel workbench (`0.70 × 0.92 × 3.40 m`) with bench vice, tall steel tool cabinet (`z = -2.80`), stacked spare tyres (`z = +2.80`), and an upright oil drum (`z = -3.50`).
    - One Note Different (2030): a wheeled steel **OBD-cloud diagnostic trolley** (`0.66 × 1.18 × 0.56 m`, dark blue-grey with a glowing teal diagnostic screen) parked beside the north-east workshop corner (`x = -0.10, z = -3.40`) for clearing firmware lockouts on modern Borg trucks and farm tractors.
  - **East parts & reception office (`x = +0.76 .. +5.16, z = -4.16 .. +4.16`)**:
    - Divided from the repair bay by a `0.16 m` painted blockwork partition at `x = +0.68` with a flush `1.10 × 2.20 m` internal doorway at `z = +0.80` and a `1.80 × 1.10 m` glazed workshop viewing window at `z = -1.60` (`sill: 1.05 m`).
    - Contains a timber-and-steel parts `counter` (`x = +3.30, z = -0.20`), rear wall parts `shelf` (`x = +3.30, z = -3.76`), waiting `bench` under the front window (`x = +3.95, z = +3.70`), and a wooden stock crate beside the rear yard door.
- **Exterior details**:
  - Front (`+Z`): rolled-up dark-iron shutter box (`4.50 × 0.36 × 0.36 m`) cleanly above the `3.40 m` bay opening (`y = 3.58`), dark steel lintel (`y = 3.40 .. 3.52`), flush `1.20 × 2.25 m` red-painted office door surround (`#8f382e`) at `x = +2.20`, and glazed `1.80 × 1.35 m` front office window at `x = +4.10` (`sill: 0.95 m`).
  - Signboard (`sign_panel`): `4.60 × 0.52 m` painted metal board mounted on the east-centre front fascia (`x = +2.60, y = 3.16, z = +4.58`), safely clear of both the door/window lintels (`2.35 m`) and the roof eave soffit (`3.80 m`)!
  - Front-east island (`x = +3.30, z = +5.90`): low kerbed concrete pad carrying one classic cream-and-red diesel pump (`0.68 × 1.48 × 0.44 m`) and one slate-grey 2030 fast-charge pillar (`0.42 × 1.56 × 0.34 m`) with a glowing cyan status ring.

---

## Doors and access

Checked against `staging/gemini/access.md` (`0.70 × 1.80 m` player and `base:pickup` Borg 220 clearance):

| Opening | Wall | Centre (x, z) | Clear Width | Clear Height | Threshold | Notes |
|---|---|---|---|---|---|---|
| Drive-in service bay | `+Z` (Station St) | `(-2.20, +4.50)` | `4.20 m` | `3.40 m` | `0.00 m` (flush) | Open shutter bay; fits Borg 220 pickup with > 1 m side clearance. |
| Front office door | `+Z` (Station St) | `(+2.20, +4.50)` | `1.20 m` | `2.25 m` | `0.00 m` (flush) | Step-free entry straight into the parts office. |
| Bay-to-office door | Interior (`x = +0.68`) | `(+0.68, +0.80)` | `1.10 m` | `2.20 m` | `0.00 m` (flush) | Links parts counter directly to the workshop bay. |
| Rear yard door | `-Z` (quarry lane) | `(+2.20, -4.50)` | `1.10 m` | `2.20 m` | `0.00 m` (flush) | Flush exit to the stone-walled back yard. |

All walls, trim, and roof elements are `>= 0.04 m` thick (above the `3 cm` minimum).

---

## Three things a player can use

Grounded in `docs/objects.md`:

1. **The open `4.20 × 3.40 m` drive-in bay and workbench bay (drive-in/hide/repair)**
   - **What it is**: A full-depth stone workshop bay with an open front shutter, west steel workbench, oil drum, and spare tyres.
   - **Use**: Drive a smoking Borg pickup or stolen saloon straight inside out of street sightlines, roll the spare tyres out across the bay entrance, or slip out the interior office door and rear yard exit while leaving the vehicle parked under cover.
   - **Before You, After You**: Quarry fitters and hill farmers pull vehicles in between `08:00` and `17:00` for tyre patches and leaf-spring swaps. Park a battered city sedan across the bay and the mechanic walks round from the parts counter tapping his wrench on the bonnet.

2. **The 2030 OBD-cloud diagnostic trolley (One Note Different prop — inspect/shove/cover)**
   - **What it is**: The wheeled slate-steel diagnostic cart sitting in the north-east corner of the repair bay with a bright teal screen showing Borg drivetrain diagnostics.
   - **Use**: Inspect the live fault readout, shove it across the concrete floor as rolling cover, or wheel it beside a parked vehicle inside the bay.
   - **Before You, After You**: The mechanic swears at it whenever a cloud firmware lock stops a tractor from starting without a city signal.

3. **The roadside diesel pump and fast-charge island (`x = +3.30, z = +5.90` — refuel/cover/hazard)**
   - **What it is**: The twin-pillar concrete island out front combining a cream-and-red diesel pump with a slate-grey 2030 fast charger.
   - **Use**: Pull up right off Station Street to top off a diesel pickup or electric van, use the concrete kerb as cover, or clip the island during a wild turn off the dirt-track lane.
   - **Before You, After You**: Hill-farm pickups and quarry vans pause here at `06:45` and `16:15` every weekday so drivers don't waste twenty minutes detouring down to Omni Mart.

---

## Who works here

Exact `mods/base/people/jobs.json` schema:

```json
[
  { "name": "Quarry mechanic", "at": ["base:stanehollow_works", "base:stanehollow_garage"], "share": 2, "hours": [7, 17], "only_near": true }
]
```

- **Quarry mechanic** (`07:00–17:00`): Keeps Stanehollow's Borg pickups, hill-farm tractors, and pit-track stock cars moving, switches the front fuel pump on from inside the east office, and uses the old 1908 forge anvil outside the west wall whenever an iron bracket needs straightening by hand.

---

## Who lives here

Nobody lives in the garage (`0` residents). The mechanic walks five minutes down from Stone Row (`base:stone_row`).

---

## What people say

Exact `mods/base/talk/` schema (four lines, One Note Different):

```json
{
  "about": "Lines for the mechanic at Stanehollow Old Hole Garage (stanehollow_garage).",
  "lines": [
    {
      "id": "stanehollow_garage_01",
      "job": "Quarry mechanic",
      "text": "Sven Borg built his first quarry tubs right under this stone roof in nineteen-oh-eight; that brick flue on the west wall's still his."
    },
    {
      "id": "stanehollow_garage_02",
      "job": "Quarry mechanic",
      "text": "New Borg two-twenties won't clear a brake fault without phoning the cloud server in Port Accord — half my week is standing by the teal trolley waiting for hill signal."
    },
    {
      "id": "stanehollow_garage_03",
      "job": "Quarry mechanic",
      "text": "Put a fast-charge post next to the diesel pump last spring; quarry lorries still burn diesel, and the new hill-farm vans want forty minutes on the cable."
    },
    {
      "id": "stanehollow_garage_04",
      "job": "Quarry mechanic",
      "text": "If you've bent an axle down on the worked-out pit dirt track, drive it straight into the bay and leave the keys on the parts counter."
    }
  ]
}
```

---

## Its sign

- **Main fascia (`sign_panel`, `4.60 × 0.52 m` above the east office front)**: Weathered iron-red painted steel panel `#8f382e` bordered in off-white `#e6e2d4` with bold industrial block capitals:
  - **`OLD HOLE GARAGE · TYRES · DIESEL · BORG SERVICE`**
- **Historic plaque (small cast-iron plate beside the west bay jamb)**: Dark iron `#2c2f33` with raised pale letters: **`SITE OF S. BORG'S FORGE · 1908`**.

---

## What a player will try (the What If rule)

1. **Blast a dusty `base:pickup` off the Stanehollow dirt track straight into the `4.20 × 3.40 m` open bay at fifty miles an hour, smashing through the spare tyres and the diagnostic trolley.**
   - *What happens*: The bay's `8.32 m` depth lets a pickup shoot straight inside under the iron shutter, scattering the stacked tyres and knocking the glowing diagnostic cart into the rear stone wall while the mechanic dives behind the east parts counter.

2. **Clip the standalone front-east diesel pump and fast-charge island (`x = +3.30, z = +5.90`) while drifting round the corner off Station Street.**
   - *What happens*: Both pillars sit completely unshielded by any canopy post on a low `0.14 m` concrete island, making them an irresistible target for sparks, emergency shutoff alarms, and dramatic corner misses.

3. **Sprint straight through the open service bay, turn right through the interior office door (`x = +0.68`), and burst out the flush `-Z` rear yard door into the quarry lane.**
   - *What happens*: The L-shaped indoor cut-through lets a player on foot vanish behind solid `34 cm` Stanehollow quarry stone and emerge on the back lane completely out of sight of Station Street.

Next: staging/gemini/stanehollow_garage.py.
