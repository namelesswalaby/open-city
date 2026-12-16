# Building Sheet: `motel` (Highway Bar Motel)

## Chosen
- **Block**: `base:motel` (`mods/base/blocks/motel.tscn`, title `"Motel"`, standing on the Old Highway in `out_roads`, *"motels, filling stations and car dealers on the old highway"*).
- **Models & scene**:
  - **Guest wings (`motel_rooms.glb` × 3 + `motel_stair.glb` × 2)**: L-shaped two-storey complex enclosing the north and west edges of the asphalt car park (`RowWest` at `(-25, 0, -28)`, `RowEast` at `(3, 0, -28)`, and `Wing` turned 90° at `(-30, 0, -11.8)` — **42 shut guest rooms**, 7 per floor per block, cream `#e9dcc0` stucco, retro `#2f7f86` teal floor bands, terracotta `#c0543a` numbered doors, through-wall AC units under every window, and continuous upper `2.2 m` walkways reached by two open 18-step exterior concrete stairs `StairEast` at `(17, 0, -26.6)` and `StairWing` at `(-28.9, 0, 2.2)`).
  - **Walk-in Motel Office (`motel_office.glb` at `(26, 0, 18)`, `walk_in = true`)**: `12 × 10 × 4.5 m` single-storey office on the south-east corner under a teal-trimmed entry canopy (`1.8 × 2.4 m` open doorway, west window watching the entire car park), lit warm amber (`RoomLightOffice`), containing `Counter` (`(24.5, 0.46, 15.6)`), `Sofa` (`(21.2, 0.4, 18.5)`), `Chair` (`(29.5, 0.46, 20.5)`), `Bin` (`(22.0, 0.4, 21.6)`), a teal 12-hook key board behind the counter, and an open `1.0 × 2.2 m` back doorway into the manager's private back room; `Dumpster` tucked behind the north office wall at `(30.0, 0.7, 10.8)`.
  - **Kerbside neon sign (`motel_sign.glb` at `(34, 0, 35)`)**: `9.4 m` steel pole holding a `6.6 × 3.0 m` double-sided cream panel with coral-red `#ff3b5c` `MOTEL` neon + border tubes, a green `#4dff7a` `VACANCY` strip below, and an amber `#ffb23b` neon arrow pointing west into the car park.
  - **Car park**: 25 painted bays (`BackBay1..16` and `WingBay1..9`), four parked guest sedans (`Car1..4`, maroon, slate-blue, cream, and forest green), `IceCrate` (`(-6.0, 0.4, -26.6)` tucked beneath the north walkway), and `Lamp1..3`.
- **Name**: **Highway Bar Motel** (named for the historic Highway Bar toll junction on the Old Highway, `mods/base/lore/city.md` line 21; the kerb pole keeps its canonical glowing `MOTEL` / `VACANCY` tubes).
- **Currency**: omitted / relative only; no real-world chains, brands, or people.

---

## Why it is here (Star Trek V)

Built in 1966 beside the Old Highway for lorry drivers and travelling reps arriving too late for Circle hotels, the 42-room Highway Bar Motel never renovated past its teal railings and coral neon — and in 2030 that is the exact reason it stays three-quarters full every night. Long-haul contractors working the Wendwater plant and MRMC shifts rent ground-floor rooms by the week because it costs half what a Lakegate flat does, out-of-towners avoid the Circle's camera-linked hotel check-ins by paying cash across `Counter` under the green `VACANCY` light, and the motel sits just far enough out past the Collar that nobody checks your passenger's name so long as your car fits between the painted white lines (`BackBay1..16`).

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/people.json` and 24-hour motel coverage):

```json
[
  { "name": "Motel desk clerk", "at": ["base:motel"], "share": 2, "hours": [7, 19] },
  { "name": "Motel night clerk", "at": ["base:motel"], "share": 1, "hours": [19, 7] },
  { "name": "Motel housekeeper", "at": ["base:motel"], "share": 2, "hours": [9, 16] }
]
```

*(The day desk clerk and night clerk split the `Counter` inside `motel_office` round the clock — keeping one eye on the west window overlooking `BackBay1..16`, handing keys off the 12-hook teal board, and buzzing the green `VACANCY` switch off whenever a Wendwater shutdown fills all 42 doors; two housekeepers work `09:00–16:00` climbing `StairEast` and `StairWing` with linen bundles, hauling bags to `Dumpster` behind the office, and refilling supplies around `IceCrate`.)*

---

## Who lives here

Row in the exact form of `mods/base/people/homes.json`:

```json
{
  "homes": {
    "base:motel": 2
  }
}
```

- **Office back room (`motel_office.glb`, behind the `1.0 × 2.2 m` rear partition door) & Room 101**: the motel's owner-manager **Nora Halstead** and her brother **Len** (who covers the `19:00–07:00` night desk and fixes noisy window AC units on the upper walkway). Keeping the two resident clerks on-site means the office stays staffed at 03:00 when every other storefront on the Old Highway is dead.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The motel office counter, key board & waiting sofa (`Counter`, `Sofa`, `Chair`)**
   - **Where**: inside the walk-in corner office (`motel_office.glb` at `(26, 0, 18)`): `Counter` (`heavy` 90 kg, `(24.5, 0.46, 15.6)`) beneath the 12-hook teal key board, `Sofa` (`soft`, `heavy` 50 kg, seats at `0.42 m` at `(21.2, 0.4, 18.5)`), and `Chair` (`wood`, `light` 6 kg, seat at `0.45 m` at `(29.5, 0.46, 20.5)`).
   - **When used**: step up to `Counter` to rent a no-questions room for the night (passing time, saving/resting, and letting heat cool off out past the Collar), sit (`[E] Sit`) on the sagging office `Sofa` watching headlights swing past the west window, or duck through the open `1.0 × 2.2 m` back doorway into the manager's back room when the clerk steps outside.
   - **Before You, After You**: before you walk under the teal canopy at dusk, a tired driver from Oxgate signs the paper register on `Counter` while the clerk lifts a plastic-tagged key off the teal board; after you leave, the night clerk flips a magazine open behind the counter and flicks on the buzzing amber `RoomLightOffice` bulb.

2. **The two-storey exterior walkways & concrete stairs (`StairEast`, `StairWing`)**
   - **Where**: `StairEast` (`(17, 0, -26.6)`) climbing `3.0 m` onto the continuous `56 m` north upper balcony of `RowEast` and `RowWest`, and `StairWing` (`(-28.9, 0, 2.2)`) climbing onto the `28 m` west balcony of `Wing`, each `2.2 m` deep behind a `1.0 m` solid teal rail (`height: waist`, cover when crouched per `docs/objects.md`).
   - **When used**: climb up for an unobstructed high-ground vantage overlooking the entire `25`-bay car park, the Old Highway, and the neon pylon (`Sign`), crouch behind the solid `1.1 m` rail during a shootout, or vault the rail (`vault` verb) to drop straight onto the roof of `Car1..4` parked below (`BackBay1..16`).
   - **Before You, After You**: before you climb `StairEast` in the morning, a housekeeper pushes past Room 204 humming softly while two through-wall AC units clatter along the stucco; after you head back down, a long-term Wendwater contractor steps out onto the rail in socks to look down at his car in `BackBay5` and goes back inside.

3. **The walkway ice-and-supply corner (`IceCrate`) & rear office dumpster (`Dumpster`)**
   - **Where**: `IceCrate` (`crate`, `armful` 20 kg, `(-6.0, 0.4, -26.6)`) tucked in the shadow between `RowWest` and `RowEast` under the concrete upper balcony, and `Dumpster` (`car_only` 250 kg, `(30.0, 0.7, 10.8)`) tucked out of sight behind the north wall of `motel_office`.
   - **When used**: grab `IceCrate` (`carry` verb) to haul or stack against the stair railing, grab a cold drink or ice scoop beside the walkway seam, or duck behind the `250 kg` office `Dumpster` (`height: waist/head`) to break line-of-sight from Old Highway patrol cars sweeping past `Sign`.
   - **Before You, After You**: before you walk along the north walkway, a guest in a windbreaker scoops ice by `IceCrate` while glancing at the maroon sedan (`Car1`); after you move on, the night clerk carries a black bin bag out of the office door and heaves it over the `Dumpster` rim behind the office.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "motel_day_1",
      "job": ["Motel desk clerk"],
      "hours": [7, 19],
      "text": "Cash gets you a key off the board, card gets you a receipt. Neither one gets your plate sent to the Circle."
    },
    {
      "id": "motel_day_2",
      "job": ["Motel desk clerk"],
      "text": "Upstairs rooms stay quieter when the Old Highway lorries downshift at the lights. Take the east stair."
    },
    {
      "id": "motel_day_3",
      "job": ["Motel desk clerk"],
      "mood": ["warm"],
      "text": "Half our regulars are Wendwater pipefitters who'd rather sleep here than pay Lakegate rents."
    },
    {
      "id": "motel_day_4",
      "job": ["Motel desk clerk"],
      "mood": ["short"],
      "text": "Checkout's eleven sharp. If your car's still straddling two bays at noon, I call Tallis's tow truck."
    },
    {
      "id": "motel_night_1",
      "job": ["Motel night clerk"],
      "hours": [19, 7],
      "text": "Green strip's still lit, so we've got a bed. Don't rev whatever you're driving under the second-floor walkway."
    },
    {
      "id": "motel_night_2",
      "job": ["Motel night clerk"],
      "text": "That red MOTEL neon buzzes loud enough to hear from the sofa when the fog rolls off the Wend."
    },
    {
      "id": "motel_night_3",
      "job": ["Motel night clerk"],
      "mood": ["short"],
      "text": "If you're hiding from somebody inside the Collar, pay upfront and park nose-in by the west wing."
    },
    {
      "id": "motel_night_4",
      "job": ["Motel night clerk"],
      "saw": "crime",
      "text": "Take it back out onto the highway! I'm not cleaning broken glass off twenty-five bays at three in the morning."
    },
    {
      "id": "motel_house_1",
      "job": ["Motel housekeeper"],
      "hours": [9, 16],
      "text": "Forty-two rooms and half the AC boxes still rattle like tin cans. Len hits them with a shoe and calls it serviced."
    },
    {
      "id": "motel_house_2",
      "job": ["Motel housekeeper"],
      "text": "Mind the concrete step at the foot of the east stair — rain pools right on the bottom tread."
    },
    {
      "id": "motel_house_3",
      "job": ["Motel housekeeper"],
      "mood": ["warm"],
      "text": "Old Highway's a quiet stretch once the morning rush clears. You can watch the planes drop toward the airfield from the top rail."
    },
    {
      "id": "motel_house_4",
      "job": ["Motel housekeeper"],
      "mood": ["short"],
      "text": "Don't dump takeaway boxes behind the office dumpster — seagulls find them before the council lorry does."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **MOTEL** + glowing **VACANCY** strip + pointing amber arrow (mounted `7.6 m` high on the `9.4 m` kerbside steel pole `Sign` at `(34, 0, 35)`, facing east and west down the Old Highway so drivers spot the glow half a kilometre out; **HIGHWAY BAR MOTEL — OFFICE** is painted neatly in `#2f7f86` teal across the `#f4f1e8` office canopy trim over the open south door).
- **Colours (hex)** (strictly matching `art/motel.py` & `motel.tscn` `glow.gd`):
  - `MOTEL` & frame neon (`neon`): `#ff3b5c` (coral-red neon, `Color(1, 0.23, 0.36, 1)`)
  - Vacancy plate (`neon_vac`): `#4dff7a` (vivid mint-green neon, `Color(0.3, 1, 0.48, 1)`)
  - Turn-in arrow (`neon_arrow`): `#ffb23b` (warm highway amber, `Color(1, 0.7, 0.23, 1)`)
  - Stucco walls & sign backing: `#e9dcc0` warm cream / `#f2efe4` ivory
  - Trim bands, walkway rails & canopy accent: `#2f7f86` (mid-century motel teal)
  - Guest room doors: `#c0543a` (terracotta)
- **Lettering**: tall retro 1960s squared tubular neon capitals (`0.11 m` tubes) with rounded stroke corners, glowing crimson over a pulsing green vacancy bar and amber entry arrow — the quintessential Old Highway beacon after dark.

---

## What a player will try (the What If rule)

1. **Riding a dirt bike straight up `StairEast` (`1.2 m` wide, 18 steps with a solid ramp underneath!) and tearing full speed down the entire `56 m` second-floor balcony past fourteen terracotta room doors**: Because `motel_stair.glb` has a continuous solid ramp collider beneath its `1.2 m`-wide steps (`s.beam(..., solid=True, seen=False)`), a motorcycle or dirt bike rides straight up onto the `3.0 m`-high concrete walkway, weaves past the teal posts and through-wall AC boxes while guests shout behind shut doors, and either vaults over the `1.0 m` rail onto the car park below or rides back down `StairWing` on the west flank!
2. **Pulling a stolen car straight into `WingBay7` beside `Car4` to lay low — or driving it straight through the office glass (`6.4 m` front window) right past `Sofa` into `Counter`**: Backing a hot car nose-in between the parked guest sedans (`Car1..4`) under the L-shaped overhang breaks aerial sightlines from overhead helicopters (and puts you outside Port Accord's inner camera grid), whereas ramming the south office glass (`glass` kind: `shatter`) sends `Sofa` and `Bin` flying across the floor and wakes the night clerk with a shotgun or frantic police call from behind `Counter`.
3. **Turning the two-storey L-shaped balconies (`RowWest`, `RowEast`, `Wing`) into a defensive fortress during a police standoff**: Taking the upper concrete walkway gives waist-high solid cover (`rail` hit box `1.1 m` high), clear firing arcs across all 25 bays (`Lamp1..3`) and both open stairways (`StairEast`, `StairWing`), and a fast escape drop off the west end over `Car4` onto the Old Highway if officers rush both flights simultaneously.

Next: staging/gemini/sheet_omni_mart_quarry_road.md.
