# Design: Oxgate Old Cemetery Gatehouse & Caretaker Lodge (`oxgate_cemetery_lodge`)

## Chosen

- **Town**: Oxgate (`docs/towns/oxgate.md` item 31 *"The old cemetery on the road out of town"*, plus Round 1's `design_oxgate_flats_corner.md` and Round 2's `design_oxgate_bowling_alley.md`).
- **Building**: **`oxgate_cemetery_lodge`** — **Oxgate Old Cemetery Stone Gatehouse & Caretaker Lodge (1888)**, a `13.0 × 10.0 m` (`130 m²`) Indiana-limestone Gothic-Revival carriage gatehouse combining a wide central drive-through stone arch (`4.20 × 3.85 m` clear for hearses, trucks, and Borg pickups), a walkable west caretaker's ledger & plot-map office, an east stone bellcote & wrought-iron pedestrian gate wing with tool room, steep slate roofs (`7.80 m` ridge, `10.10 m` open stone bellcote finial), and wrought-iron entrance gates pinned cleanly open. Largest of Standing List Round 3's four buildings.
- **Access**: Completely step-free flush drive-through gravel lane (`4.20 × 3.85 m` clear through the central carriage arch), step-free flush east pedestrian passage (`1.80 × 2.85 m` clear), and step-free flush west caretaker office entry (`y = 0.04 m` flagstone floor, open `1.20 × 2.25 m` oak doorway facing the central arch & open `1.10 × 2.15 m` rear cemetery door on `-Z`, measured cleanly for the `0.70 × 1.80 m` player).
- **Voice & money**: Quiet Midwest county-seat civic voice matching Oxgate's Victorian quarter and funeral home; relative price phrasing only (no currency units).

---

## Why Oxgate lacks it (argued from `docs/towns/oxgate.md` and existing Oxgate models)

Every building in Oxgate's six signed-off district drawings plus `oxgate_funeral_home`, `oxgate_dump`, `kit_boat_ramp`, and Round 2's `oxgate_bowling_alley` now has a model — yet **`docs/towns/oxgate.md` item 31 ("The old cemetery on the road out of town")** still has **zero dedicated architectural landmark**. A Midwest river city founded in 1816 with a grand Victorian quarter and an 1890s funeral home (`oxgate_funeral_home`) does not bury two centuries of its glassblowers, millhands, and founders behind a chain-link fence; it enters its hillside burying ground through an 1888 Indiana-limestone carriage gatehouse and caretaker's lodge where the groundsman keeps the cloth-bound burial ledgers, rings the tolling bell for processions, and unlocks the iron gates at seven every morning.

---

## Why it is here (Star Trek V)

Built in 1888 out of quarry-faced Indiana limestone when Oxgate's railroad boom filled the original downtown churchyard and the city council bought forty acres out the national road, the gatehouse is maintained by the Oxgate Cemetery Board out of a perpetual-care trust seeded by nineteenth-century mill owners and topped up by county lot fees. In 2030, the open bellcote still holds a dark bronze tolling bell, the caretaker keeps both the 1888 leather plot books and a dusty desktop lookup terminal on the oak counter inside the west lodge room, and the tall wrought-iron carriage gates stay pinned open to the stone piers from dawn until dusk so funeral processions, mowers, and Sunday afternoon visitors roll straight through.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Road out of town, `-Y` in Blender); rear faces `-Z` (cemetery drives & headstones, `+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `13.00 m` wide (`x = -6.50 .. +6.50`) × `10.00 m` deep (`z = -5.00 .. +5.00`):
  - **Central Drive-Through Carriage Archway (`x = -2.10 .. +2.10`, `z = -3.40 .. +3.40`)**: `4.20 m` clear width × `3.85 m` clear height under a stepped limestone-and-slate gabled gatehouse bridge (`7.80 m` ridge) with a carved blank limestone name tablet (`sign_panel`, `3.60 × 0.56 m`) spanning above the front `+Z` arch.
  - **West Walkable Caretaker's Lodge & Ledger Office (`x = -6.50 .. -2.10`, `z = -4.20 .. +4.20`)**: `4.40 × 8.40 m` stone office wing under a steep cross-gabled Welsh-slate roof (`6.85 m` ridge) with a tall limestone fireplace chimney on the west gable (`y = 8.10 m`).
  - **East Pedestrian Gate Wing, Bellcote & Tool Alcove (`x = +2.10 .. +6.50`, `z = -3.60 .. +3.60`)**: stone pier and arched pedestrian walk (`x = +2.10 .. +3.90`, `1.80 × 2.85 m` clear) beside a compact `2.60 × 7.20 m` stone grounds-tool alcove (`x = +3.90 .. +6.50`, open `-Z` cemetery tool doorway `1.20 × 2.15 m`), crowned directly above the arch junction (`x = +2.10`) by a proud **open limestone Gothic bellcote (`y = 7.40 .. 10.10 m`)** housing a hanging bronze tolling bell!
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Roadway & floor: central carriage drive & pedestrian walk flush at `y = 0.02 m` compacted gravel/cobble; west caretaker lodge & east tool alcove flush at `y = 0.04 m` dark flagstone floor.
  - Stone walls: `0.40 m` thick rusticated Indiana limestone (`#b8b0a0`) with dressed pale-limestone arch voussoirs, corner quoins, plinth, and eaves coping (`y = 3.90 m`).
- **Doors & Clearances (measured for vehicles & the `0.70 × 1.80 m` player)**:
  - **Central Carriage Archway (`+Z` to `-Z`)**: `4.20 m` clear wide × `3.85 m` clear tall (Borg 220 & hearses pass with `> 0.7 m` per side and `> 1.9 m` headroom); two tall wrought-iron carriage gate leaves (`2.00 × 2.60 m` each) stand pinned cleanly open inward against the inner arch piers (`>= 3.96 m` clear between pinned gate leaves).
  - **East Pedestrian Archway (`+Z` to `-Z`)**: `1.80 m` wide × `2.85 m` tall clear walk.
  - **West Caretaker's Lodge Doors**: open `1.20 × 2.25 m` oak door facing east into the sheltered carriage arch (`x = -2.10, z = +1.20`) AND open `1.10 × 2.15 m` oak door facing north (`-Z`, `x = -4.30, z = -4.20`) straight into the cemetery grounds.
  - **East Tool Alcove Door**: open `1.20 × 2.15 m` timber service door facing north (`-Z`, `x = +5.20, z = -3.60`).
- **Walkable interior layout (West Caretaker's Lodge, `3.60 × 7.60 m` clear)**:
  - **Burial Ledger & Plot Map Table (`x = -4.90, z = +1.60`)**: heavy oak counter desk holding a thick leather-bound burial ledger, cemetery section map sheet, brass desk lamp, and a small black lookup computer monitor.
  - **West Stone Hearth & Iron Stove (`x = -5.85, z = -1.20`)**: raised stone hearth supporting a dark cast-iron potbelly stove with vertical flue pipe rising cleanly into the stone chimney breast.
  - **North Oak Bookshelf & Key Board (`x = -5.40, z = -3.55`)**: tall timber archive bookcase packed with dated bound registers and a brass gate-key hook board.
  - **East Tool Alcove (`x = +4.30 .. +6.10, z = -3.20 .. +3.20`)**: grounded timber workbench, long-handled spade & rake leaning in the corner, and coiled dark-green watering hose.
- **Exterior props & signs (`sign_panel`)**:
  - Prominent blank carved limestone cemetery-name tablet (`sign_panel`, `3.60 × 0.56 m`) set cleanly above the front `+Z` carriage arch (`y = 4.65 m`).
  - Glazed dark-iron cemetery hours & section-map cabinet (`sign_panel`, `1.10 × 0.80 m`) mounted on the front-west stone wall beside a grounded carved-stone waiting bench (`x = -4.30, z = +4.65`).

---

## Three things a player can use

1. **Burial Ledger & Plot Map Table** (`props/ledger_desk`, west lodge at `-4.90, 0.90, +1.60`)
   - *When used*: `[E] Open Ledger` flips the heavy cloth-bound volume open to hand-inked section maps of Oxgate's 1816–2030 burials (and shows the caretaker's sticky note reminding drivers to lock the south-east mower shed).
   - *Before You, After You*: On weekday mornings (`08:30–11:30`), visitors and funeral-home clerks step in from the arch doorway to lean over the plot map while the caretaker checks a section number.
2. **Bellcote Tolling Rope** (`props/bell_rope`, east pier inside pedestrian arch at `+2.35, 1.35, 0.00`)
   - *When used*: `[E] Pull Bell Rope` rings a slow, resonant bronze toll from the open limestone bellcote overhead that carries out across the road and headstones.
   - *Before You, After You*: When a hearse rolls through the carriage arch from `oxgate_funeral_home`, the groundsman stands by the east pier and pulls three measured tolls.
3. **Front Limestone Waiting Bench & Section Map Case** (`street/bench`, front-west wall at `-4.30, 0.04, +4.65`)
   - *When used*: `[E] Sit` looks out toward the national road beside the wrought-iron gates under the shade of the stone lodge gable.
   - *Before You, After You*: Elderly town walkers catching their breath before walking up the cemetery hill rest here for `60 s` while checking the glass section map beside them.

---

## Sign & colours

- **Sign (`sign_panel`)**: `OXGATE CEMETERY · EST. 1888` (carved blank Indiana-limestone arch tablet `#f0ece0`, wrought-iron black `#24272b`, weathered bronze bell `#7e6844`).
- **Palette**: Rusticated Indiana limestone `#b8b0a0`, dressed pale limestone trim `#d4cdc0`, Welsh slate roof `#3d434a`, wrought iron `#24272b`, dark oak doors & ledger desk `#5c412b`, weathered bronze `#7e6844`, dark flagstone floor `#5e5d59`, gravel drive `#948f84`, plaster interior `#dfd9c8`, blank `sign_panel` `#f0ece0`.

Next: `staging/gemini/oxgate_cemetery_lodge.py`.
