# Port Accord Central Police Station (`base:police_station`)

## Chosen

- **Block**: `mods/base/blocks/police_station.tscn` (`base:police_station`, `"Police Station"`, models from `art/police_station.py`: `police_station.glb`, `police_garage.glb`, `yard_wall.glb`). Placed last in the city-block series as the fullest block on the map.
- **Layout**: A three-storey red-brick headquarters (`38 × 10 × 20 m`, `#8a5a48`, stone plinth `#a8a090`, `14 m` rooftop radio mast topped with a blue beacon at `y = 24.15 m`) fronted by a walk-in pale-stone **Front Office** (`16 × 4.2 × 9 m`, royal-blue `#2a4fb0` canopy, `9.0 × 0.9 m` sign board, twin blue police lamps on iron posts) and flanked on the east by a drive-in two-bay **`police_garage`** (`14 × 4.6 × 12 m`, `4.4 × 3.4 m` open bays) linked directly into Booking through a sally-port door. The entire ground floor is walkable and partitioned into seventeen rooms split at a barred corridor gate (`x = 1`):
  - **Public & Police side (west)**: Front Office (three waiting seat banks, glazed reception counter, two desks), Squad Room (six desks, six chairs, three cabinets), Records, Interview Rooms 1 & 2, Locker Room (five lockers, bench), Evidence Room (two shelves, two crates), Armoury (three lockers, crate), Dispatch (two desks, cabinet), and Back Hall to the rear yard.
  - **Jail & Custody side (east)**: Glazed Visitation room, Booking hall (twin counters, Property Room, two Holding Cells with bunks and toilets), glazed Control Room overlooking the three-table Day Room, two-stove Custody Kitchen, and five barred north Cells (each with bunk and toilet).
  Outside: `2.2 m` walled rear yard with twelve yellow-lined bays, a guarded east `YardGate` (`[31, 21.5]`) between two barriers, **four awake `base:police_car`s** (two out front, two in the rear yard), one **navy custody `base:van`** (`#1f2a44`), garage tyres/barrel/shelf/crate, cones, bench, trash can, and yard dumpster.
- **Name**: **Port Accord Central Police Station** (Divisional HQ & Custody Suite on the Plat).
- **Jobs**: `mods/base/people/jobs.json` already assigns **Police clerk** (`[9, 17]`) to `base:police_station`. That row is kept verbatim alongside optional **Duty sergeant** (`[7, 19]`) and **Custody officer** (`[19, 7]`) rows for round-the-clock dispatch, booking, and cell-block coverage.
- **No currency units**: Bail, fixed penalties, and court surcharges use relative phrasing only.

---

## Why it is here (Star Trek V)

Port Accord runs half its traffic enforcement through automated camera poles and AI magistrates now, which freed up desk budgets — and left the real brick station on the Plat dealing with everything a camera cannot handcuff: harbour fights off the Yards, stolen forecourt cars, late-night break-ins along Eastfield, custody transfers, and citizens storming into the Front Office demanding a human being explain why their plate got flagged twice on the Spine.

The building was designed in the old solid civic fashion — brick over stone plinth, two blue lanterns by the doorway, and a single heavy corridor dividing the working station on the west from the seven-cell custody block on the east. Bringing detainees straight into the east `police_garage` sally port lets patrol crews unload out of sight of the front pavement and walk two paces into Booking, past the Property Room and the two holding cells, while the Control Room watches both the three-table Day Room and the five north cells through `3.0 × 1.2 m` toughened glass.

---

## Who works here

Exact `mods/base/people/jobs.json` schema. The first row is canonical in `jobs.json`; the next two are optional additions for full shift coverage across Dispatch, Booking, and Custody:

```json
[
  { "name": "Police clerk", "at": ["base:police_station"], "share": 1, "hours": [9, 17] },
  { "name": "Duty sergeant", "at": ["base:police_station"], "share": 1, "hours": [7, 19] },
  { "name": "Custody officer", "at": ["base:police_station"], "share": 1, "hours": [19, 7] }
]
```

- **Police clerk** (`09:00–17:00`): Sits behind the `4.0 × 1.15 m` Front Office reception glass, logging lost property, pulling paper folders from Records, and booking family slots for the glazed Visitation room.
- **Duty sergeant** (`07:00–19:00`): Works the Squad Room and north Dispatch desks, briefs patrol crews rolling out of the five front bays and twelve rear yard bays, signs off Evidence crates and Armoury lockers, and supervises YardGate access.
- **Custody officer** (`19:00–07:00`): Runs the east Booking counters, Property Room, two-stove Kitchen, and glazed Control Room overnight — booking detainees in through the garage sally port and doing half-hour checks along the five north cells and two holding cells.

---

## Who lives here

Nobody officially resides at the station (`base:police_station` is not in `mods/base/people/homes.json`), though the seven steel-barred bunks across the two holding cells and five main cells rarely stay completely empty on a Friday night.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live entities inside `mods/base/blocks/police_station.tscn`:

1. **The four patrol cars and navy custody van (`base:police_car` × 4, `base:van` × 1 — enter/drive/siren)**
   - **What they are**: Two awake patrol cars parked out front (`[12, 22]` and `[20, 22]`) plus two more patrol cars and the dark-navy custody van (`#1f2a44`) parked inside the walled north yard (`z = -28`) past the guarded `YardGate`.
   - **Use**: Climb straight into a front patrol car with working lightbar and siren, or sneak through the `police_garage` or Back Hall door into the walled yard to drive off in the navy custody van — smashing straight between the two east barriers (`[33, 15]` and `[33, 28]`).
   - **Before You, After You**: Patrol crews rotate cars between the front bays, the two open garage bays, and the rear yard bays across shift changes. Pinch one right off the front pavement and the YardGate guard and Dispatch desk light up instantly.

2. **The Evidence, Armoury, and Property Room lockers and crates (`base:locker` × 9 heavy, `base:crate` × 4 medium, `base:shelf` × 4 heavy — open/carry/barricade)**
   - **What they are**: Five lockers in the Locker Room, three in the Armoury, one in the Property Room, plus four wooden crates across Evidence, Armoury, Property, and the two-bay `police_garage`.
   - **Use**: Walk straight past the open barred corridor gate (`x = 1`) to rummage through Evidence crates, stash contraband inside a spare locker, or haul crates and the heavy squad-room chairs to jam the narrow `1.0 m` corridor doors or the `1.2 m` sally-port door into the garage.
   - **Before You, After You**: Officers keep seized goods tagged on the Evidence shelves and personal effects bagged in the Property Room off Booking. Carry an Evidence crate straight out past the Front Office waiting seats and nobody pretends not to notice.

3. **The seven barred cells, bunks, and glazed Control Room (`base:bunk` × 7, `base:chair` × 20, `base:glass_pane` × 4 — sit/lie/shatter)**
   - **What they are**: Five main north cells and two south holding cells (each with open swing-bar gates, steel `bunk`, and `toilet`), overlooked by the Control Room (`3.0 × 1.2 m` glass) and connected to the three-table Day Room and glazed Visitation booth (`3.4 × 1.2 m` glass).
   - **Use**: Walk straight into any cell and sit on the bunk, peer through the Control Room glass like the custody officer, or smash the Front Office (`4.0 × 1.15 m`), Visitation (`3.4 × 1.2 m`), and Control Room (`3.0 × 1.2 m`) panes to create new shortcuts across every secure divider on the ground floor.
   - **Before You, After You**: All seven cell gates stand swung open during daytime cleaning and inspections; once an arrest comes through the sally port, Custody moves detainees from the holding cells to the north block while Dispatch logs the booking.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, grounded in Port Accord's mix of old brickwork and 2030 automated policing (AI traffic-court friction, camera-grid blind spots, electronic evidence tags, automated sally-port plate logs):

```json
{
  "about": "Lines for staff at Port Accord Central Police Station (base:police_station).",
  "lines": [
    {
      "id": "police_clerk_01",
      "job": "Police clerk",
      "text": "If you're here about a Spine camera ticket, I can't cancel it — the AI court issues them and only their portal hears appeals."
    },
    {
      "id": "police_clerk_02",
      "job": "Police clerk",
      "text": "Visitation glass is round the right-hand door; keep bags on the waiting seats and no leaning on the reception pane."
    },
    {
      "id": "police_clerk_03",
      "job": "Police clerk",
      "text": "Every lost bicycle, drone, and wallet in the Plat ends up in our Records shelves, and half the owners never check back."
    },
    {
      "id": "police_clerk_04",
      "job": "Police clerk",
      "text": "The two blue lamps outside are LED replicas now, though the electrician still wired them to flicker just enough to look proper in the fog."
    },
    {
      "id": "police_sergeant_01",
      "job": "Duty sergeant",
      "text": "The YardGate guard stands between the two east barriers for a reason — public foot traffic stays in the Front Office, not wandering past the patrol bays."
    },
    {
      "id": "police_sergeant_02",
      "job": "Duty sergeant",
      "text": "City Hall thinks the rooftop mast and two hundred camera poles do all the policing; tell that to whoever's fighting outside the Yards at two in the morning."
    },
    {
      "id": "police_sergeant_03",
      "job": "Duty sergeant",
      "text": "Garage bay two needs a front tyre before evening shift; spare casings are stacked right by the oil barrel."
    },
    {
      "id": "police_sergeant_04",
      "job": "Duty sergeant",
      "text": "Keep your hands off the Evidence crates and Armoury lockers — every shelf's chipped to log who opens it."
    },
    {
      "id": "police_custody_01",
      "job": "Custody officer",
      "text": "Sally port leads straight from the garage into Booking; once a detainee steps past that door, shoes and laces go straight onto the Property shelf."
    },
    {
      "id": "police_custody_02",
      "job": "Custody officer",
      "text": "Five cells on the north wall, two holding cells by the desk, and on Port Accord race weekend we still run out of bunks before midnight."
    },
    {
      "id": "police_custody_03",
      "job": "Custody officer",
      "text": "Control Room glass looks straight over all three Day Room tables; two stoves in the back kitchen run till ten, then it's cold sandwiches out of the fridge."
    },
    {
      "id": "police_custody_04",
      "job": "Custody officer",
      "text": "Yes, all the cell gates stand swung open while we mop — walk inside if you're curious, just don't expect me to bring you breakfast."
    }
  ]
}
```

---

## Its sign

- **Main Front Office signboard (`9.0 × 0.9 m`, mounted at `y = 4.95 m` above the blue canopy)**: Royal police-blue steel fascia `#2a4fb0` with a bold crisp white bar `#e6e6e1` and clean sans-serif capitals:
  - **`PORT ACCORD POLICE · CENTRAL STATION`**
- **Entry & bay plates**: Flanking twin illuminated blue glass box lanterns (`#2a4fb0` in dark iron frames `#3a3a40`), blue bay-number plates (`BAY 1`, `BAY 2`) over the twin `police_garage` roller shutters, and a white-on-blue warning plate at `YardGate`: **`POLICE VEHICLES ONLY · AUTHORISED PERSONNEL BEYOND BARRIERS`**.

---

## What a player will try (the What If rule)

1. **Drive a stolen car straight into Bay 1 of the open `police_garage`, sprint through the `1.2 m` sally-port door into Booking, smash the Control Room glass, and run the full `38 m` length of the ground floor past the barred corridor gate (`x = 1`) and out the front door under the blue lamps.**
   - *What happens*: Because every single room on the ground floor — garage, Booking, Day Room, Control Room, Visitation, corridor, Squad Room, Evidence, Armoury, and Front Office — is physically connected and walkable, a player can run a complete movie-style station break-in (or jailbreak) from back bay to front pavement in one unbroken loop!

2. **Hijack the dark-navy custody `van` (`[5.25, -28]`) inside the walled north yard and smash straight between the `YardGate` barriers while dragging both cones onto the road.**
   - *What happens*: The `yard_wall` (`2.2 m` high on west, north, and east) funnels every getaway straight past the east `YardGate` guard and twin front patrol cars — setting up an immediate siren chase straight off the station apron.

3. **Drive a patrol car right up onto the front stone pavement, smash the `5.0 × 1.6 m` Front Office glass window, and knock over all three banks of waiting `seats` before reversing back onto the street.**
   - *What happens*: The wide front pavement (`26 × 12 m`) gives a clean run-up straight between the two blue police lamps; shattering the front window sends waiting seats flying against the glazed reception counter while every officer in the Squad Room pours out through the staff door.

Next: staging/gemini/design_damhead_store.md.
