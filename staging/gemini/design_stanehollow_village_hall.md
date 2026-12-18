# Design: Stanehollow Stone Village Hall & Township Reading Room (`stanehollow_village_hall`)

## Chosen

- **Town**: Stanehollow (`staging/gemini/sheet_stanehollow_pub.md` through `sheet_stanehollow_farm.md`, plus Round 1's `design_stanehollow_garage.md` and Round 2's `design_stanehollow_post_office.md`).
- **Building**: **`stanehollow_village_hall`** — **Stanehollow Village Hall & Township Reading Room (1911)**, a `9.0 × 12.0 m` single-storey coursed-stone civic hall with a steep Welsh-slate gable roof, louvered timber ridge cupola, front stone vestibule porch, low timber speaker's platform, tea-urn serving hatch, and glazed parish notice board (`108 m²`, `6.70 m` ridge). Second smallest of Standing List Round 3's four buildings.
- **Access**: Completely step-free flush entry (`y = 0.04 m` oiled-pine floor) from the gravel village apron (`+Z`) through wide open `1.60 × 2.30 m` double timber-and-glass vestibule doors under a gabled stone porch, plus an open `1.15 × 2.15 m` flush rear fire/catering door on `-Z` (measured cleanly for the `0.70 × 1.80 m` player).
- **Voice & money**: Quiet upland stone-village voice matching Stanehollow's sheets; relative price phrasing only (no currency units).

---

## Why Stanehollow lacks it (argued from Stanehollow's sheets and Rounds 1–2)

Stanehollow now has `The Plug and Feather` pub, the Co-op general shop, the stone chapel, the farmstead, its tractor-and-car repair shop (`stanehollow_garage`), and its tiny one-clerk post office (`stanehollow_post_office`). What the village still completely lacks is a **dry, neutral public room** big enough for twenty to fifty people at once. You cannot hold a township road-grading vote in the taproom without a row, the chapel belongs to Sunday worship, and the post office barely fits three farmers with parcel slips. Every real upland stone village has a stone **Village Hall / Reading Room** where the parish council argues over ditch culverts on Tuesday nights, retirees play whist on Thursdays, the Saturday produce & jumble tables set up out of the rain, and harvest suppers run off a single humming stainless tea urn.

---

## Why it is here (Star Trek V)

Built in 1911 by public subscription out of stone quarried half a mile up the hollow after a winter flood washed out the old schoolhouse, the hall is held in trust by five village trustees who rent it for a modest cleaning fee to election clerks, quilt circles, and touring county-health flu clinics. In 2030 the original oak wainscot and cast-iron radiators still anchor the room, while a modern ceiling projector hangs from the middle roof truss and a laminated fibre-broadband router blinks quietly over the tea hatch because the hall is also the village's designated power-cut warm hub when freezing rain drops the overhead lines.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Village Road / green, `-Y` in Blender); rear catering yard faces `-Z`; east is `+X`; west is `-X`.

- **Footprint**: `9.00 m` wide (`x = -4.50 .. +4.50`) × `12.00 m` deep (`z = -6.00 .. +6.00`), plus a projecting front gabled stone entrance porch (`4.00 m` wide × `1.80 m` deep, `z = +6.00 .. +7.80`) with flush stone threshold.
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free oiled-pine strip hall floor).
  - Outer walls: `0.38 m` thick dressed-and-coursed limestone/gritstone (`#948e80`) with pale dressed corner quoins, stone plinth, eaves at `y = 3.90 m`, and steep slate gable roof rising to `y = 6.70 m` ridge crowned by a dark-timber and copper-capped octagonal/square ridge ventilator (`y = 7.75 m`).
- **Doors (measured for the `0.70 × 1.80 m` player)**:
  - **Front porch double doors (`+Z`)**: centred at `x = 0.00, z = +7.80`, open `1.60 × 2.30 m` forest-green timber double doors pinned open inward, leading straight through the `1.80 m` stone vestibule (`open 1.60 × 2.30 m` inner arch) into the main hall.
  - **Rear catering/fire door (`-Z`)**: at `x = +2.60, z = -6.00`, open `1.15 × 2.15 m` flush rear door opening onto a small concrete delivery pad.
- **Windows**:
  - Three tall arched-head multi-pane hall windows along BOTH east (`+X`) and west (`-X`) side walls (`z = -2.80, 0.00, +2.80`, `1.30 × 1.90 m`), plus a circular stone-trimmed gable oculus (`0.90 m` diameter) above the front porch roof.
- **Walkable interior layout (`8.24 × 11.24 m` clear hall)**:
  - **North Raised Timber Speaker's Stage (`z = -5.60 .. -3.30`, `y = 0.04 .. 0.44 m`)**: low `0.40 m` oak dais spanning `x = -3.90 .. +1.60` (leaving `x = +1.60 .. +4.12` flush at floor level straight to the rear door!), reached by two broad flush timber steps on the south front (`x = -2.40 .. +0.20`), holding a wooden speaker's lectern, township banner rail (`sign_panel`), and a folded projector screen on the north wall.
  - **Main Hall Floor (`z = -3.00 .. +5.40`)**: wide open centre aisle (`>= 2.40 m` clear straight through) flanked by four long folding wooden supper tables (two west, two east) with grounded timber benches/folding chairs, plus a stack of spare chairs tucked cleanly against the south-west corner.
  - **East Kitchenette & Tea-Urn Hatch (`x = +3.30 .. +4.12, z = -3.20 .. -0.40`)**: painted timber serving counter with a gleaming stainless tea urn, ceramic mug tray, and half-height pass-through hatch framing.
  - **Exposed Timber Collar-Tie Roof Trusses**: three sturdy dark-oak trusses spanning the ceiling (`y = 3.85..5.60 m`) with hanging enamel hall lamps.
- **Exterior props & signs (`sign_panel`)**:
  - Carved limestone date-and-name tablet (`sign_panel`, `2.60 × 0.46 m`) inset cleanly on the front porch gable above the entrance arch.
  - Glazed green-timber village events notice board (`sign_panel`, `1.20 × 0.80 m`) mounted on the front-east stone wall beside a grounded timber waiting bench (`x = +3.10, z = +6.45`).

---

## Three things a player can use

1. **Stainless Tea Urn & Serving Hatch** (`props/tea_urn`, east counter at `+3.60, 0.96, -1.80`)
   - *When used*: `[E] Pour` fills a plain white ceramic mug with steaming tea (short gentle hiss and steam puff) and restores warmth/stamina on rainy nights.
   - *Before You, After You*: On weekday afternoons and Tuesday council nights, two villagers stand at the hatch talking over mugs before carrying them back to the folding tables.
2. **Raised Oak Lectern & Township Stage** (`props/lectern`, north stage at `-1.10, 0.44, -4.15`)
   - *When used*: `[E] Tap Microphone` sends a brief dry feedback chirp echoing off the stone walls and makes any seated NPCs in the hall glance up toward the stage.
   - *Before You, After You*: The township clerk stacks meeting agendas on the lectern every second Tuesday while volunteers unfold tables across the hall.
3. **Front Village Notice Board & Bench** (`street/bench`, front-east wall at `+3.10, 0.04, +6.45`)
   - *When used*: `[E] Sit` faces the village road beneath the glazed notice cabinet where harvest supper flyers and bus-schedule changes are pinned.
   - *Before You, After You*: Walkers coming back from the Co-op pause on this bench for `40–60 s` to read the latest parish notices and rest grocery bags out of the wind.

---

## Sign & colours

- **Sign (`sign_panel`)**: `STANEHOLLOW VILLAGE HALL · 1911` (blank dressed limestone gable tablet `#f0ece0`, forest-green painted timber doors & notice cabinet `#2f5440`).
- **Palette**: Coursed stone `#948e80`, dressed limestone quoins/trim `#cfc8b8`, Welsh slate roof `#3d434a`, forest-green doors `#2f5440`, oiled pine floor `#a68256`, dark oak trusses & benches `#5c422c`, plaster interior `#e2dccb`, stainless urn `#b0b8bf`, verdigris vent cap `#547d6d`, blank `sign_panel` `#f0ece0`.

Next: `staging/gemini/stanehollow_village_hall.py`.
