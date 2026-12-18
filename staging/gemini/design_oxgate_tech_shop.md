# Design: Oxgate Technical College Welding & Diesel Trade Hall (`oxgate_tech_shop`)

## Chosen

- **Town**: Oxgate (`docs/towns/oxgate.md` item 33 *"The second college, small and technical, out the national road past the last houses"*, plus `design_oxgate_flats_corner.md`, `design_oxgate_bowling_alley.md`, and `design_oxgate_cemetery_lodge.md`).
- **Building**: **`oxgate_tech_shop`** — **Oxgate Technical College — Welding, CNC & Diesel Lab Hall (1974)**, a `14.0 × 10.0 m` (`140 m²`) single-storey golden-buff-brick and ribbed-steel vocational trade hall (`6.10 m` high industrial shop bay + `4.40 m` glazed front student lobby/entry wing) with an open `4.20 × 3.80 m` drive-in diesel bay, interior steel welding booths, blue CNC mill & lathe benches, overhead yellow steel I-beam bridge crane, student locker row, and blank roadside campus **`sign_panel`**. Largest of this round's four buildings.
- **Access**: Completely step-free flush concrete shop & lobby slab (`y = 0.04 m`) through BOTH the wide open `4.20 × 3.80 m` west diesel/equipment roll-up bay (`+Z`) and the open `1.80 × 2.35 m` east glazed student entrance (`+Z`) under a cantilevered steel canopy, plus a flush `1.40 × 2.25 m` rear scrap/cylinder-cage service door on `-Z` (measured cleanly for vehicles & the `0.70 × 1.80 m` player).
- **Voice & money**: Plain, hands-on Midwest vocational-campus voice; relative price phrasing only (no currency units).

---

## Why Oxgate lacks it (argued from `docs/towns/oxgate.md` and existing Oxgate models)

Every downtown district, both Beepis works, the university (`oxgate_old_main`, `kit_dormitory`), the dump, the boat ramp, the truck stop, the scrapyard, the coke works site, and the old cemetery gatehouse (`oxgate_cemetery_lodge`) now have models or staged scripts — yet **`docs/towns/oxgate.md` item 33 ("The second college, small and technical, out the national road past the last houses")** has **zero dedicated building** anywhere in the repository. While Oxgate University (`item 19`) trains teachers, accountants, and liberal-arts undergraduates behind brick quads, the small technical college out the national road is where Oxgate's diesel mechanics, CNC machinists, industrial electricians, and Beepis packaging-line technicians actually learn their trades — and its unmistakable architectural signature is a 1970s buff-brick-and-steel trade-shop lab hall with a drive-in diesel bay and overhead yellow bridge crane.

---

## Why it is here (Star Trek V)

Built in 1974 with state vocational-education bonds and matching machinery grants from Beepis and the county trucking firms so local high-school graduates would not have to leave Oxgate County to train as diesel mechanics and millwrights, the Technical College sits out the national road where land was cheap enough for big shop bays and student pickup parking. In 2030 its evening classes are fuller than its morning ones: Beepis pays tuition for packaging-line operators upgrading into robotics & PLC troubleshooting, while daytime cohorts still cut mild steel in the west welding booths and pull injector pumps on donated truck engines beneath the yellow five-tonne bridge crane.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (National Road campus drive, `-Y` in Blender); rear faces `-Z` (welding-gas cylinder yard & scrap-steel rack, `+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `14.00 m` wide (`x = -7.00 .. +7.00`) × `10.00 m` deep (`z = -5.00 .. +5.00`), plus a `1.80 m` front concrete entry apron (`z = +5.00 .. +6.80`) and a cantilevered steel canopy sheltering the east student lobby doorway (`x = +1.00 .. +6.80, z = +5.00 .. +6.60`).
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free sealed grey industrial concrete shop floor).
  - Outer walls: `0.32 m` thick — golden-buff 1970s brick lower wall (`y = 0.00 .. 4.10 m`), ribbed steel-blue industrial upper cladding band (`4.10 .. 5.95 m`) topped by dark-steel coping parapet (`6.10 m`) and twin cylindrical rooftop welding-fume exhaust stacks (`y = 7.40 m`).
- **Doors (measured for trucks & the `0.70 × 1.80 m` player)**:
  - **West Drive-In Diesel & Equipment Bay (`+Z`)**: centred at `x = -3.40, z = +5.00`, wide open `4.20 × 3.80 m` bay (clears Borg 220 & tractors easily) with stowed grey overhead sectional door hanging inside, twin yellow crash bollards, and painted safety-yellow bay guide lines.
  - **East Student Lobby Double Door (`+Z`)**: centred at `x = +3.60, z = +5.00`, open `1.80 × 2.35 m` anodized-aluminium glazed double door pinned open inward under the cantilevered steel canopy, flanked by tall ribbon lobby glass.
  - **Rear Gas-Yard Service Door (`-Z`)**: at `x = +3.80, z = -5.00`, open `1.40 × 2.25 m` steel service door beside an exterior steel-mesh welding-gas cylinder cage holding tall green argon & red acetylene tanks.
- **Walkable interior layout (`13.36 × 9.36 m` clear high-bay trade hall)**:
  - **Overhead Yellow 5-Tonne Bridge Crane (`y = 4.55 m`)**: twin heavy safety-yellow steel I-beam crane girders spanning the west/center shop (`x = -6.65 .. +1.20`) carrying a dark-steel electric hoist trolley and hanging hook block well above headroom.
  - **West Diesel & Welding Bay (`x = -6.50 .. +0.40`)**: clear drive-in diesel bay (`x = -5.50 .. -1.30`) plus two open-fronted dark-steel **welding booths** (`x = -6.20, z = -3.60..-1.20`) with grounded steel weld tables, vise, and red-orange welding curtain headers.
  - **East CNC, Lathe & Student Locker Wing (`x = +1.40 .. +6.60`)**: two industrial blue-grey **CNC mill / engine lathe machine stations** (`x = +3.20, z = -2.20` and `x = +5.40, z = -2.20`) with control screens & green status beacons, a row of blue steel student tool lockers along the east wall (`x = +6.30, z = +0.80..+4.20`), and an instructor's steel podium near the lobby entrance.
- **Exterior props & signs (`sign_panel`)**:
  - Prominent blank campus hall **`sign_panel`** (`6.20 × 0.78 m`) mounted cleanly on the upper ribbed-steel fascia (`y = 5.05, z = +5.08`).
  - Grounded steel-and-concrete campus bench (`x = +5.40, z = +5.55`) beneath the east lobby canopy, plus a small blank trade-schedule **`sign_panel`** (`0.85 × 0.70 m`) beside the student doorway.

---

## Three things a player can use

1. **Overhead Bridge Crane Pendant** (`props/crane_pendant`, west shop pier at `-1.05, 1.35, -0.50`)
   - *When used*: `[E] Jog Crane` sounds a brief amber warning chime and slides the yellow bridge-crane trolley a couple of metres along the overhead I-beam with a low electric gear hum.
   - *Before You, After You*: During afternoon and evening shop sessions, an instructor stands beside the diesel bay demonstrating crane slings while two students take notes at the podium.
2. **CNC Mill Control Console** (`props/cnc_mill`, east lab at `+3.20, 1.25, -2.20`)
   - *When used*: `[E] Cycle Spindle` lights the green beacon on top of the blue enclosure and plays a smooth `4 s` spindle ramp-up whine before coasting to a stop.
   - *Before You, After You*: Evening upskilling students from Beepis stand at the two blue CNC enclosures running dry-run toolpaths from `18:00` to `21:00`.
3. **Front Canopy Student Bench** (`street/bench`, front-east apron at `+5.40, 0.04, +5.55`)
   - *When used*: `[E] Sit` looks out toward the national road campus drive under the cantilevered canopy.
   - *Before You, After You*: Students in steel-toe boots and safety glasses sit here for `5–10 minutes` drinking coffee between morning welding lab and afternoon diesel theory.

---

## Sign & colours

- **Sign (`sign_panel`)**: `OXGATE TECHNICAL COLLEGE · TRADE & WELDING LAB` (blank cream upper fascia `sign_panel` `#f0ece0`, steel-blue ribbed cladding `#3a556e`, 1970s golden-buff brick `#c4a678`).
- **Palette**: Golden-buff brick `#c4a678`, ribbed steel-blue upper fascia `#3a556e`, dark-steel coping & columns `#333940`, safety-yellow crane & bollards `#e2b62a`, CNC machine blue `#35668c`, concrete shop floor `#9e9c96`, welding-curtain amber-red `#c44b2b`, anodized aluminium `#aeb6bd`, glass `#314652`, argon green `#3d6e4c`, acetylene red `#b5322a`, blank `sign_panel` `#f0ece0`.

Next: `staging/gemini/oxgate_tech_shop.py`.
