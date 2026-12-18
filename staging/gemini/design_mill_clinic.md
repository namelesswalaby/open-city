# Design: Tolvermill Valley Walk-In Clinic (`mill_clinic`)

## Chosen

- **Town**: Tolvermill / Mill Falls (`staging/gemini/town_mill.md`, plus Round 1's `design_mill_pub.md` and Round 2's `design_mill_firehouse.md`).
- **Building**: **`mill_clinic`** — **Tolvermill Valley Health Clinic**, an `11.0 × 10.0 m` single-storey warm-brick and painted-clapboard rural walk-in clinic with a deep step-free covered drop-off canopy, waiting room, reception counter, and open nurse-practitioner exam & blood-draw bay (`110 m²`, `5.20 m` hipped roof peak). Third smallest of Standing List Round 3's four buildings.
- **Access**: Completely zero-step flush concrete entry (`y = 0.04 m` linoleum floor) beneath a wide `2.40 m` drop-off canopy (`+Z`) through an open `1.50 × 2.30 m` glazed aluminium doorway (easy wheelchair and stretcher clearance), plus an open `1.20 × 2.20 m` flush rear ambulance/supply door on `-Z` (measured cleanly for the `0.70 × 1.80 m` player).
- **Voice & money**: Plain, practical Midwest mill-town working voice; relative price phrasing only (no currency units).

---

## Why Tolvermill lacks it (argued from `town_mill.md` and Rounds 1–2)

Round 1's `mill_pub` gave Tolvermill a late-night table after the `21:40` works coach and Round 2's `mill_firehouse` covered emergency fire response across the covered bridge. Yet `staging/gemini/town_mill.md` shows an unmistakable everyday gap right beside `Tolvermill Chemist`:

> *"Since 2004 it belongs to **three-shift labour**: Wendwater Laboratories pharmaceutical plant hands five kilometres east, young families and hybrid clerks who bought affordable halves of `Glebe Cottages`... and a handful of older mill-era retirees... stopping by `Tolvermill Chemist` before `20:00`."* (`town_mill.md`, "Who Tolvermill is for" & "Where they go in the evening")

Tolvermill has a working pharmacy (`Tolvermill Chemist`) where shift workers and retirees pick up prescriptions every afternoon — yet **nowhere in the village to actually get a prescription written, a wrench-cut stitched up from `mill_garage`, a child's ear checked, or a blood-pressure reading logged** without losing half a shift driving out to Port Accord or Oxgate's hospital. A compact valley clinic run by one rotating nurse practitioner and a reception clerk completes the village's everyday civic backbone.

---

## Why it is here (Star Trek V)

Built in 1998 on a corner parcel behind Main Street out of buff brick wainscot, pale sage clapboard, and a low hipped shingle roof, the clinic is split-funded by the county rural health district and a quiet occupational-health retainer from Wendwater Laboratories — because it costs Wendwater less to keep a nurse practitioner five minutes from its plant than to lose three-shift operators for four hours at a city urgent-care desk. In 2030, an automated blood-pressure cuff kiosk hums beside the waiting-room magazine rack, retirees walk over from `Glebe Cottages` on Tuesday mornings for flu shots, and the pharmacy clerk down the block still walks paper refill notes across the street whenever the county telehealth link blinks out in river fog.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Main Street / clinic drop-off apron, `-Y` in Blender); rear faces `-Z` (staff parking & medical-supply/ambulance apron, `+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `11.00 m` wide (`x = -5.50 .. +5.50`) × `10.00 m` deep (`z = -5.00 .. +5.00`), plus a projecting `2.40 m` deep covered front drop-off canopy (`x = -4.20 .. +1.20, z = +5.00 .. +7.40`, supported by three grounded white square columns on brick plinths with `3.15 m` clearance).
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free warm speckled vinyl/linoleum clinical floor).
  - Outer walls: `0.28 m` thick — warm buff brick wainscot (`y = 0.00 .. 1.15 m`), painted pale-sage clapboard siding above (`y = 1.15 .. 3.40 m`), white fascia trim, hipped charcoal-shingle roof rising from `y = 3.40 m` eaves to a `5.25 m` ridge with a small metal rooftop HVAC unit tucked on the rear slope.
- **Doors (measured for the `0.70 × 1.80 m` player)**:
  - **Front clinic door (`+Z`)**: centred at `x = -1.50, z = +5.00`, open `1.50 × 2.30 m` glazed aluminium doorway pinned open inward beneath the drop-off canopy (`clear >= 1.40 × 2.26 m`).
  - **Rear supply/ambulance door (`-Z`)**: at `x = +2.80, z = -5.00`, open `1.20 × 2.20 m` flush steel door under a small rear rain hood.
- **Windows**:
  - Wide front waiting-room triple window (`x = +2.60, z = +5.00`, `2.80 × 1.50 m`), side exam/office windows on east and west walls (`z = -1.40, +2.00`), and rear lab window (`x = -2.20, z = -5.00`).
- **Walkable interior layout (`10.44 × 9.44 m` clear floor, wide `>= 2.20 m` accessible corridors)**:
  - **Front-East Waiting Room (`x = -0.50 .. +5.20, z = +0.50 .. +4.72`)**: two rows of grounded teal-vinyl clinical waiting chairs (6 seats total), low birch coffee table with health pamphlets, and a seated **2030 automated blood-pressure kiosk** (`x = +4.45, z = +2.20`) with cuff cradle and glowing pale-blue screen.
  - **Central Reception & Check-In Counter (`x = -4.90 .. -0.80, z = +0.40 .. +1.80`)**: curved/L-shaped oak-and-laminate reception desk with lowered wheelchair check-in wing, monitor, chart folders, and open `1.50 m` doorway straight into the back clinical hallway.
  - **North-West Open Exam & Treatment Bay (`x = -5.10 .. -0.30, z = -4.72 .. -0.50`)**: padded teal medical examination table on a white steel base, rolling doctor's stool, stainless counter with sink & sharps/glove dispenser, wall-mounted eye chart (`sign_panel`), and hanging pale-blue privacy curtain rail (curtain pushed open so the bay is fully walkable).
  - **North-East Lab & Blood-Draw Alcove (`x = +0.50 .. +5.10, z = -4.72 .. -0.50`)**: padded phlebotomy armchair with swing-arm tray, upright white vaccine/sample refrigerator, and wide open passage straight through to the rear supply door (`x = +2.80, z = -5.00`).
- **Exterior props & signs (`sign_panel`)**:
  - Prominent blank clinic fascia **`sign_panel`** (`4.40 × 0.56 m`) mounted cleanly along the front drop-off canopy fascia (`y = 3.44, z = +7.45`).
  - Grounded steel-and-oak drop-off bench (`x = +2.60, z = +5.55`) beneath the front waiting-room window, plus a slim roadside clinic-hours post (`sign_panel`, `0.70 × 0.90 m`) at the front-west corner of the canopy apron (`x = -4.60, z = +6.90`).

---

## Three things a player can use

1. **Automated Blood-Pressure Kiosk** (`props/bp_kiosk`, east waiting wall at `+4.45, 0.04, +2.20`)
   - *When used*: `[E] Check Blood Pressure` sits the player down for a brief soft compressor whirr and prints a neutral little chime on the pale-blue screen (or warns comically if the player just sprinted here from across the bridge).
   - *Before You, After You*: Older Tolvermill retirees drop in between `09:30` and `11:30` to sit at the cuff kiosk for `45 s` before walking next door to `Tolvermill Chemist`.
2. **Examination Table & Eye Chart** (`props/exam_table`, north-west bay at `-3.20, 0.04, -2.75`)
   - *When used*: `[E] Sit on Exam Table` hops the player up onto the crinkly paper-lined teal table facing the wall eye chart; standing up rustles the paper roll.
   - *Before You, After You*: Off-shift Wendwater hands and mechanics from `mill_garage` wait in the open exam bay while the nurse practitioner pulls chart notes from the reception counter.
3. **Front Canopy Bench** (`street/bench`, front apron at `+2.60, 0.04, +5.55`)
   - *When used*: `[E] Sit` faces Main Street out of the rain while waiting for a lift or the `13:40` works coach.
   - *Before You, After You*: Parents with kids or patients waiting on a neighbour's pickup sit here for `60 s` after checking out at the front counter.

---

## Sign & colours

- **Sign (`sign_panel`)**: `TOLVERMILL VALLEY CLINIC · WALK-IN & FAMILY HEALTH` (blank cream canopy fascia `sign_panel` `#f0ece0`, calm clinical teal trim `#2c6b74`, warm buff brick `#bda07c`).
- **Palette**: Warm buff brick `#bda07c`, pale sage clapboard `#b7c4b5`, white fascia/trim `#f2efe7`, charcoal shingle roof `#42474e`, clinical teal accent `#2c6b74`, anodized aluminium `#aeb6bd`, warm vinyl floor `#d6cfc2`, oak reception desk `#8c6b46`, stainless steel `#b4bcc4`, cyan kiosk screen `#88d4e6`, blank `sign_panel` `#f0ece0`.

Next: `staging/gemini/mill_clinic.py`.
