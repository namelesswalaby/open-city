# Design: Stanehollow Stone Schoolhouse & Branch Library (`stanehollow_schoolhouse`)

## Chosen

- **Town**: Stanehollow (`staging/gemini/sheet_stanehollow_pub.md` through `sheet_stanehollow_farm.md`, plus `design_stanehollow_garage.md`, `design_stanehollow_post_office.md`, and `design_stanehollow_village_hall.md`).
- **Building**: **`stanehollow_schoolhouse`** — **Stanehollow Old Schoolhouse & County Branch Library (1894)**, a compact `8.5 × 7.5 m` single-storey coursed-stone one-room rural schoolhouse with a steep slate gable roof, square timber-and-copper bell turret (`6.90 m` finial), arched classroom windows, and a walkable branch-library / study interior (`63.75 m²`). Chosen as the **smallest** of this round's four buildings.
- **Access**: Completely step-free flush entry (`y = 0.04 m` worn oak-plank floor) from a gravel front yard (`+Z`) through an open `1.30 × 2.25 m` painted-burgundy timber door under a bracketed timber rain porch, plus an open `1.10 × 2.15 m` flush rear garden/playground door on `-Z` (measured cleanly for the `0.70 × 1.80 m` player).
- **Voice & money**: Quiet upland stone-village voice matching Stanehollow's sheets; relative price phrasing only (no currency units).

---

## Why Stanehollow lacks it (argued from Stanehollow's sheets and prior rounds)

Stanehollow now has its pub (`The Plug and Feather`), Co-op shop, chapel, farmstead, tractor repair shop (`stanehollow_garage`), post office (`stanehollow_post_office`), and village hall (`stanehollow_village_hall`). What it still lacks is a **daily quiet room for children, students, and older readers** — somewhere to borrow books, use a desktop printer and quiet broadband desk without ordering a pint or waiting for Tuesday council night, and leave farm kids at an after-school homework table when the county school bus drops them at the crossroads. Every historic upland stone village preserves its nineteenth-century one-room schoolhouse on the lane edge, adapted by the county library service into a part-time branch library and study room.

---

## Why it is here (Star Trek V)

Built in 1894 out of local gritstone by the township school board, the school taught eight grades under one bell until the county consolidated rural schools into Oxgate in 1967. Rather than let the limestone shell fall in, the county library board bought the freehold for a nominal sum and turned the single tall classroom into a three-day-a-week rural branch library and winter warm reading room. In 2030, the original slate blackboard still spans the north wall behind the librarian's oak desk, a stainless outdoor book-return chute stands beside the front porch, and two glowing public computer terminals sit along the sunny west window for residents filing online tax or farm-subsidy forms.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Village Lane, `-Y` in Blender); rear faces `-Z` (walled grass yard, `+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `8.50 m` wide (`x = -4.25 .. +4.25`) × `7.50 m` deep (`z = -3.75 .. +3.75`), plus a `1.30 m` deep front flagstone apron (`z = +3.75 .. +5.05`) sheltered over the doorway by a timber-bracketed slate rain hood.
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free worn oak-plank floor).
  - Outer walls: `0.36 m` thick coursed local stone (`#968f80`) with dressed pale-limestone corner quoins, plinth, tall mullioned schoolhouse windows, eaves at `y = 3.70 m`, steep Welsh-slate gable roof rising to `y = 6.05 m` ridge, and a classic front-ridge **square louvered schoolhouse bell turret** (`y = 5.80 .. 6.95 m`) holding a small cast-bronze school bell!
- **Doors (measured for the `0.70 × 1.80 m` player)**:
  - **Front lane door (`+Z`)**: centred at `x = 0.00, z = +3.75`, open `1.30 × 2.25 m` painted-burgundy timber door pinned open inward (`clear >= 1.20 × 2.22 m`), framed by dressed limestone jambs and a carved stone lintel tablet (`sign_panel`, `2.20 × 0.38 m`).
  - **Rear yard door (`-Z`)**: at `x = +2.20, z = -3.75`, open `1.10 × 2.15 m` flush door leading to the old rear schoolyard.
- **Windows**:
  - Paired tall 6-pane schoolhouse windows flanking the front door (`x = ±2.45, z = +3.75`) and two tall windows along BOTH east (`+X`) and west (`-X`) side walls (`z = -1.45, +1.45`, `1.20 × 1.80 m`) flooding the reading room with daylight.
- **Walkable interior layout (`7.78 × 6.78 m` clear single room, `>= 2.20 m` center aisle)**:
  - **North Wall Slate Blackboard & Librarian's Desk (`x = -1.20, z = -2.40`)**: original dark-green framed slate chalkboard mounted across the north wall (`x = -3.40 .. +1.00`), oak circulation desk in front with book-return tray and brass desk lamp.
  - **East Oak Bookstacks (`x = +2.80 .. +3.85, z = -1.80 .. +2.60`)**: two tall freestanding double-sided oak bookcases stocked with colourful rows of books, leaving generous `1.40 m` browsing clearance.
  - **West Study Table & Public Terminals (`x = -2.85, z = +0.55`)**: long oak library reading table with 4 grounded wooden chairs and two dark-framed 2030 public library computer terminals facing the west daylight windows.
- **Exterior props & signs (`sign_panel`)**:
  - Carved limestone schoolhouse date-and-name tablet (`sign_panel`, `2.20 × 0.38 m`) centered over the front entrance hood.
  - Painted steel **outdoor book-return drop box** (`x = +1.55, z = +4.22`, grounded on the front flagstone apron) and a grounded oak reading bench (`x = -2.45, z = +4.30`) beneath the front-west window.

---

## Three things a player can use

1. **Outdoor Book-Return Drop Box** (`props/book_drop`, front apron at `+1.55, 0.04, +4.22`)
   - *When used*: `[E] Drop Book` flips the weighted steel chute flap with a satisfying hollow metal thump as a book slides onto the padded bin inside.
   - *Before You, After You*: Villagers walking past on closed days pause for `10 s` to slide paperback loans through the slot before continuing to the Co-op.
2. **North Wall Slate Blackboard** (`props/blackboard`, north interior wall at `-1.20, 1.55, -3.35`)
   - *When used*: `[E] Write Chalk Note` leaves a fresh chalk tally or doodle on the green slate board beside the library's weekly opening hours.
   - *Before You, After You*: On weekday afternoons, local kids sit at the west oak table doing homework while the part-time librarian shelves returns along the east stacks.
3. **West Library Reading Table & Terminals** (`props/study_desk`, west window at `-2.85, 0.76, +0.55`)
   - *When used*: `[E] Sit` settles into a wooden library chair facing the glowing public terminal and tall window onto the stone lane.
   - *Before You, After You*: Older residents sit here for `2–3 minutes` reading county notices and waiting for forms to print.

---

## Sign & colours

- **Sign (`sign_panel`)**: `STANEHOLLOW SCHOOLHOUSE · COUNTY LIBRARY · 1894` (carved blank limestone header tablet `#f0ece0`, deep burgundy timber door `#6b2e32`, painted-navy steel book drop `#26415c`).
- **Palette**: Coursed stone `#968f80`, dressed limestone trim `#d1cab9`, Welsh slate roof `#3d434a`, burgundy door `#6b2e32`, worn oak floor `#9c794e`, dark oak bookcases `#63462c`, green slate blackboard `#2e4a3d`, weathered copper bellcap `#547d6d`, bronze bell `#8c7246`, book-drop navy `#26415c`, blank `sign_panel` `#f0ece0`.

Next: `staging/gemini/stanehollow_schoolhouse.py`.
