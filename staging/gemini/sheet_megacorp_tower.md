# Building Sheet: `megacorp_tower` (Megacorp Tower)

## Chosen
- **Block**: `base:megacorp_tower` (`mods/base/blocks/megacorp_tower.tscn`, title `"Megacorp tower"`, standing on the Circle in **The Towers**, paired beneath its forecourt with `mods/base/blocks/megacorp_tower_station.tscn`, the staff-only Wendwater underground station).
- **Models & scene**:
  - `megacorp_tower.glb` at `(0, 0, -10)` (`walk_in = true`, `28 × 28 m` footprint rising `108 m` to its navy crown and `118 m` to its red-tipped mast):
    - **Walk-in ground lobby (`6 m` tall)**: `20 m` glass front under a `14 × 3 m` navy canopy with a `3.0 × 3.0 m` open doorway (`DoorLight`), stone walls on the other three sides (set with Tam Merrock's salvaged 1831 quarry blocks bearing the carved M-in-a-ring, `mods/base/lore/city.md` line 275), `5.0 × 1.0 m` stone-topped navy reception desk at local `z = 5.5` (block `z = -4.5`), and an `8 × 8 m` central stone lift core with twin metal lift doors (`x = ±1.6`) beneath a `2.0 m` Megacorp mark.
    - **23 upper office floors & crown (`y = 6..118 m`)**: `#3d5a73` glass curtain wall banded in `#1d2a38` spandrels and stone corner fins (one bay in four glowing amber `neon_window` at night), topped by a `10 m` navy crown with `8.4 m` lit M-in-a-ring marks on all four sides, a glowing gold top ring (`neon_ring`), and a `10 m` mast carrying a red beacon (`neon_red`).
  - **Forecourt & station**: `megacorp_sign.glb` (`9 × 2.4 m` lit stone monument sign at `(-14, 0, 26)`), `megacorp_billboard.glb` (`(32, 0, 36)`), two dark executive sedans (`Car1` black at `(14, 0.3, 10)`, `Car2` navy at `(14, 0.3, 16)`), a parked `megacorp_van.glb` at the rear `(30, 0, -36)`, `Bench1..3`, `PlazaBin1`/`2`, `Lamp1..4`, and beneath the forecourt `megacorp_tower_station.tscn` (`6.1 m` down, twin stairs topped by three `0.93 m` brass-and-glass turnstile lanes with glowing green `#5fe08a` badge readers and glass guard booths leading down to the employees-only Wendwater/MRMC platforms).
- **Jobs**: keeps all three canonical `megacorp` rows verbatim from `mods/base/people/jobs.json` lines 40–42 and adds `Megacorp lobby receptionist` for the `5 m` stone-topped reception desk.
- **Currency**: omitted / relative only; no real-world companies, brands, or people.

---

## Why it is here (Star Trek V)

Oswin Merrock put Megacorp Tower up in 1979 on the cleared Circle quarter where his great-grandfather Tam's Stanehollow stone fronts had stood since 1831 — saving a row of marked blocks to set into the lobby wall so nobody would forget who built the city — and his daughter Coral filled its upper twenty-three floors with Port Accord's search index in 1994, pharmaceutical management in 2004, and robotics dispatch in 2019. In 2030 the `118 m` glass shaft is the switchboard of Port Accord: Mega Mart leases, Megacorp Properties rent rolls, Wendwater lab patents, MRMC driverless fleet telemetry, and the city's own camera-grid search index all converge above the `6 m` marble-and-stone lobby, while an entire private underground station sits `6.1 m` under the forecourt so engineers can ride straight from the Circle to Wendwater and the robot works without sharing a platform with the public.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (first three rows already present verbatim in `mods/base/people/jobs.json` lines 40–42):

```json
[
  { "name": "Megacorp office worker", "company": "megacorp", "at": ["base:megacorp_tower"], "share": 10, "hours": [9, 17] },
  { "name": "Megacorp manager", "company": "megacorp", "at": ["base:megacorp_tower"], "share": 2, "hours": [8, 18] },
  { "name": "Megacorp security", "company": "megacorp", "at": ["base:megacorp_tower"], "share": 1, "hours": [19, 7] },
  { "name": "Megacorp lobby receptionist", "company": "megacorp", "at": ["base:megacorp_tower"], "share": 1, "hours": [7.5, 18.5] }
]
```

*(Office workers and managers stream off the Circle pavements and up the twin forecourt station stairs from 08:00 to 18:00; the lobby receptionist staffs the `5 m` navy-and-stone desk inside the `3 m` doorway logging visitor badges and parcel deliveries; night security covers `19:00–07:00` between the lobby desk, the forecourt monument sign, and the glowing glass booths atop `megacorp_tower_station`.)*

---

## Who lives here

Nobody lives in `base:megacorp_tower` (not listed in `mods/base/people/homes.json`). Yet the tower never sleeps: one window bay in four across all twenty-three floors stays lit amber (`neon_window`) through the small hours for search-index monitors and Wendwater overnight calls, the `108 m` crown's four giant M-marks and gold halo ring dominate the skyline from every town on the map, and night-shift engineers still tap through the forecourt turnstiles at midnight.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The `5 m` navy-and-stone lobby reception desk & Tam Merrock's 1831 marked stones**
   - **Where**: directly inside the `3.0 × 3.0 m` open south glass doorway of `megacorp_tower.glb` (`(0, 0.55, -4.5)` block space, `height: waist`, `solid=True`), facing the twin metal lift doors (`x = ±1.6`) and the stone side walls inlaid with Tam Merrock's old 1831 quarry blocks.
   - **When used**: inspect the lobby directory tablet and bronze heritage plaque beside the salvaged 1831 M-stones (listing every subsidiary — Mega Mart, Megacorp Properties, Wendwater Laboratories, MRMC — and noting the tower's origin in Stanehollow Quarry), or vault the `1.12 m` desk to check the visitor log and security pass tray while the receptionist's back is turned.
   - **Before You, After You**: before you walk in under `DoorLight`, two badge-lanyard office workers stride past the desk straight to the twin lift doors while a courier signs a clipboard with the receptionist; after you step back outside, a security guard strolls round the lift core checking the camera indicator over the reception console.

2. **The three forecourt stone-plaza benches (`Bench1..3`) & lit monument sign (`StoneSign`)**
   - **Where**: across the pale `#99968c` forecourt plaza outside the tower (`Bench1` at `(-8, 0.4, 16)`, `Bench2` at `(8, 0.4, 22)`, `Bench3` at `(-8, 0.4, 32)`, kind `bench`: seats at `0.45 m` every `0.55 m`), flanking `PlazaBin1`/`2`, `Car1`/`2`, and the `9 × 2.4 m` glowing `MEGACORP` monument (`(-14, 0, 26)`).
   - **When used**: sit (`[E] Sit`) on `Bench1` or `Bench2` to watch executive sedans (`Car1`/`2`) and badge-carrying staff move between the lobby doors and the underground station stairs — though sitting too long on the forecourt draws a polite move-along from Megacorp security (`reg_megacorp_grid_2`: *"Civic grid flags loitering round the Tower forecourt"*).
   - **Before You, After You**: before you sit down at lunch, an office worker in a navy coat eats a Mega Mart sandwich on `Bench2` scrolling a phone beside `PlazaBin2`; after you stand up, a manager steps out of the glass doors, gets straight into the black sedan (`Car1`), and glances once at the glowing `MEGACORP` stone sign.

3. **The staff-only underground station turnstiles & departure boards (`megacorp_tower_station.tscn`)**
   - **Where**: twin `5.4 × 12.6 m` stair mouths (`Mouth` / `MouthLeft`) cut into the tower forecourt dropping `6.1 m` to the private Wendwater/MRMC rail platforms (`PlatformRight` / `PlatformLeft`), guarded at the top of each stair by four turnstile cabinets (`0.93 m` lanes) with glowing green badge readers and a lit glass guard booth.
   - **When used**: inspect the glowing amber departure screen (`Dress`, listing express staff trains to Wendwater Laboratories and the MRMC robot works), tap a borrowed staff pass on the green reader, or vault cleanly over the `0.93 m` turnstile barrier (`vault` verb) to drop down onto the warm-lit private platforms and catch a company train out of Port Accord.
   - **Before You, After You**: before you approach the stair mouth at shift change, a tight cluster of white-coated engineers and office staff tap badges through all three turnstile lanes in brisk single file without looking at the guard's glass booth; after you slip down the stairs, the next train hums smoothly into `PlatformRight` and the amber departure board flips to the next ten-minute interval.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different; fits alongside `reg_megacorp_grid_1`/`2` and `exp_megastaff_1..4`):

```json
{
  "lines": [
    {
      "id": "mctower_worker_1",
      "job": ["Megacorp office worker"],
      "text": "Twenty-three floors and the lifts still hesitate on floor fourteen. Somebody says the old search racks still hum behind that drywall."
    },
    {
      "id": "mctower_worker_2",
      "job": ["Megacorp office worker"],
      "hours": [8, 12],
      "text": "Mind the stone blocks by the lifts — yes, those really are Stanehollow quarry stones from eighteen-thirty. Orientation makes us read the plaque twice."
    },
    {
      "id": "mctower_worker_3",
      "job": ["Megacorp office worker"],
      "mood": ["warm"],
      "text": "Company train downstairs beats sitting on the Spine in the rain, even if the booth guard stares at your lanyard every morning."
    },
    {
      "id": "mctower_worker_4",
      "job": ["Megacorp office worker"],
      "mood": ["short"],
      "text": "If you haven't got a blue badge, you're not getting past the lift doors or the forecourt turnstiles."
    },
    {
      "id": "mctower_mgr_1",
      "job": ["Megacorp manager"],
      "text": "From quarry stone to retail to search to pills to driverless buses. Most cities fight a monopoly; Port Accord lets us pave the forecourt."
    },
    {
      "id": "mctower_mgr_2",
      "job": ["Megacorp manager"],
      "hours": [14, 18],
      "text": "Black saloon in bay one is reserved for the chair's visitors. Don't stand leaning on the wing."
    },
    {
      "id": "mctower_mgr_3",
      "job": ["Megacorp manager"],
      "mood": ["short"],
      "text": "Megacorp Properties handles tenant complaints by ticket, not in my lobby. Use the portal."
    },
    {
      "id": "mctower_mgr_4",
      "job": ["Megacorp manager"],
      "mood": ["warm"],
      "text": "Best view in the AC from the twenty-second floor — you can see all the way to Damhead Water and out to the Stanehollow pit."
    },
    {
      "id": "mctower_sec_1",
      "job": ["Megacorp security"],
      "hours": [19, 7],
      "text": "Lobby closes to non-badge holders at six. The plaza's public to walk through, not to camp on."
    },
    {
      "id": "mctower_sec_2",
      "job": ["Megacorp security"],
      "text": "Don't hop the station turnstiles. Green reader logs every tap, and a jump trips an alarm straight to the Circle patrol car."
    },
    {
      "id": "mctower_sec_3",
      "job": ["Megacorp security"],
      "saw": "crime",
      "text": "Tower perimeter cameras have a clear frame. Step away from the glass doors now."
    },
    {
      "id": "mctower_sec_4",
      "job": ["Megacorp security"],
      "mood": ["warm"],
      "text": "Quiet out here at three in the morning — just the gold ring humming a hundred metres up and the night train rumbling under the flags."
    },
    {
      "id": "mctower_recep_1",
      "job": ["Megacorp lobby receptionist"],
      "text": "Welcome to Megacorp Tower. Visitor passes require a sponsor on floors two through twenty-three."
    },
    {
      "id": "mctower_recep_2",
      "job": ["Megacorp lobby receptionist"],
      "hours": [7, 13],
      "text": "Couriers drop parcels at the rear east van bay, not across the marble floor."
    },
    {
      "id": "mctower_recep_3",
      "job": ["Megacorp lobby receptionist"],
      "mood": ["warm"],
      "text": "People from Stanehollow come in once in a while just to touch the old M-stones on the side wall and shake their heads."
    },
    {
      "id": "mctower_recep_4",
      "job": ["Megacorp lobby receptionist"],
      "mood": ["short"],
      "text": "The lifts won't open without a tap, no matter how hard you press the metal."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **MEGACORP** paired with the **M-in-a-ring** mark — carved and tube-lit on the `9.0 × 2.4 m` pale stone monument sign (`StoneSign` at `(-14, 0, 26)`), mounted `8.4 m` wide on all four faces of the `108 m` navy crown beneath a continuous glowing gold rooftop halo (`neon_ring`), repeated inside over the twin lift doors (`2.0 m` disc) and on the south-facing plaza `Billboard` (`(32, 0, 36)`).
- **Colours (hex)** (strictly matching `mods/base/brands/megacorp.json` & `art/megacorp.py`):
  - Crown, reception desk, navy cap & disc: `#163f6e`
  - Gold ring & rooftop halo (`neon_ring`): `#f2b632` (`Color(1, 0.74, 0.25, 1)`)
  - Mark `M` & `MEGACORP` tube lettering (`neon_mark` / `neon_word`): `#ffffff`
  - Mast aircraft beacon (`neon_red`): `#ff2a20`
  - Curtain-wall glass & spandrels: `#3d5a73` blue-steel glass with `#1d2a38` dark spandrels and `#c9c3b5` dressed stone corner piers
- **Lettering**: stark corporate geometric tubular capitals (`0.13 m` unit scale on the stone monument) paired with the circular white-and-gold `M` mark — understated on the stone plaza compared to Mega Mart's loud roadside box, reserving its real spectacle for the `108 m` glowing crown visible from every corner of the region.

---

## What a player will try (the What If rule)

1. **Stealing the black or navy executive sedan (`Car1`, `Car2`) right off the forecourt and smashing it straight through the `20 m` glass lobby front into the `5 m` reception desk**: There are NO bollards in front of `megacorp_tower`'s `3.0 × 3.0 m` open doorway or flanking glass panes (`z = +4` block space), so a car clears the low `0.06 m` landing slab cleanly, shatters the glass front (`glass` kind: `shatter`), and rams straight into the solid navy-and-stone reception desk (`z = -4.5`) in front of the `8 × 8 m` stone lift core — instantly triggering Circle camera alerts, security, and armed police response while leaving a wrecked executive saloon smoking right under the lobby Megacorp mark.
2. **Jumping the `0.93 m` forecourt turnstiles (`Gate` / `GateLeft`) without a badge or riding a dirt bike down the `6.1 m`-deep staff station stairs onto the Wendwater platform**: Vaulting the turnstiles triggers the green badge-reader buzzer and brings the glass-booth guard chasing down the stairs after you; riding a motorbike down the `3 m`-wide stair chute (`x0 = 7.2..10.2`) bumps straight onto the `68 m` platform where you can either hide in the tunnel shadow or leap onto an arriving staff train out of the Circle before police descend both stair mouths.
3. **Landing a helicopter right on the `108 m` tower crown roof around the `10 m` beacon mast (`megacorp_tower.glb`) or leaping off the `108 m` stone coping**: The `24 × 24 m` flat stone crown (`CW + 0.6 = 24.6 m`, `y = 108.3 m`, `solid=True`) has just enough space around the central `0.5 m` mast (`y = 108..118 m`) for a skilled pilot to set a helicopter down inside the glowing gold halo ring (`neon_ring`), turning the highest rooftop on the Circle into a sniper perch or parachute/base-jump pad over Port Accord — though clipping the central mast spins the rotor straight off into the Circle below.

Next: staging/gemini/sheet_motel.md.
