# Design: Tolvermill Mill-Street Hardware & Paint (`mill_hardware`)

## Chosen

- **Town**: Tolvermill / Mill Falls (`staging/gemini/town_mill.md`, plus `design_mill_pub.md`, `design_mill_firehouse.md`, and `design_mill_clinic.md`).
- **Building**: **`mill_hardware`** — **Tolvermill Mill-Street Hardware & Paint**, a `9.5 × 8.5 m` single-storey timber-and-clapboard false-front village hardware store (`80.75 m²`, `5.25 m` stepped wooden false-front parapet) with a covered front porch stocked with mortar bags & wheelbarrows, pegboard hand-tool aisles, paint-shaker counter, and rear lumber-pickup door. Third smallest of this round's four buildings.
- **Access**: Completely step-free flush entry (`y = 0.04 m` worn timber-plank floor) from the Main Street porch apron (`+Z`) through an open `1.45 × 2.30 m` forest-green timber doorway, plus a wide `1.60 × 2.25 m` flush rear lumber/contractor pickup door on `-Z` (measured cleanly for the `0.70 × 1.80 m` player).
- **Voice & money**: Practical DIY mill-town voice matching `town_mill.md`; relative price phrasing only (no currency units).

---

## Why Tolvermill lacks it (argued from `town_mill.md` and prior rounds)

Tolvermill now has its general store (`Rendle's`), cafe, laundromat, chemist, shade-tree mechanic (`mill_garage`), church, pub (`mill_pub`), volunteer firehouse (`mill_firehouse`), and clinic (`mill_clinic`). Yet `staging/gemini/town_mill.md` spells out the exact defining ethic of Tolvermill's residents — which currently has **no dedicated shop**:

> *"Nobody comes to Tolvermill to show off a car; they live here because a timber roof past the Collar still leaves enough pay to **mend your own clapboards**... Homeowners and DIYers want to keep their freeholds out of Megacorp Properties' hands..."* (`town_mill.md`, "Who Tolvermill is for" & "What its people want")

`Rendle's General Store` sells groceries and mill-ground flour, and `mill_garage` fixes axles and brakes — yet when a homeowner at `Glebe Cottages` needs a gallon of exterior primer, a box of galvanized roofing nails, a cedar clapboard patch, or a copper pipe elbow on Saturday morning, they have to drive all the way to Oxgate's big-box strip unless Tolvermill has its own plain **village hardware & paint store**.

---

## Why it is here (Star Trek V)

Opened in 1951 as the timber mill's retail supply counter and bought out by the foreman's nephew when the grist mill shut in 1962, the clapboard false-front store survived the 1980s slump because every older house in Tolvermill constantly needs caulk, furnace filters, and shingle tar. In 2030 it stays comfortably in the black by cutting keys on a brass grinder, mixing custom porch paint on a vibrating steel shaker, and stocking odd-sized brass fittings that big-box stores stopped carrying ten years ago. The owner keeps a bright red wheelbarrow chained to a porch post outside as a permanent shopfront sign.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Main Street, `-Y` in Blender); rear lumber yard apron faces `-Z`; east is `+X`; west is `-X`.

- **Footprint**: `9.50 m` wide (`x = -4.75 .. +4.75`) × `8.50 m` deep (`z = -4.25 .. +4.25`), plus a `1.80 m` deep covered front wooden boardwalk porch (`z = +4.25 .. +6.05`, flush at `y = 0.04 m`) under a sloped corrugated galvanized tin porch awning supported by four timber posts.
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free worn oil-darkened plank shop floor).
  - Outer walls: `0.26 m` thick painted faded-ochre/cream horizontal clapboard (`#dfd6bf`) with forest-green corner trim & window casings (`#2f5642`), stepped Midwest timber false-front facade rising to `y = 5.30 m` along `+Z`, concealing a simple low-pitched corrugated-steel gable roof behind (`y = 3.55 .. 4.85 m`).
- **Doors (measured for the `0.70 × 1.80 m` player)**:
  - **Front Main Street door (`+Z`)**: centred at `x = 0.00, z = +4.25`, open `1.45 × 2.30 m` green timber-and-glass doorway pinned open inward (`clear >= 1.36 × 2.26 m`), flanked by two broad timber-silled display windows (`x = ±2.80, 2.40 × 1.75 m`).
  - **Rear lumber-pickup double door (`-Z`)**: centred at `x = -1.60, z = -4.25`, wide open `1.60 × 2.25 m` service door opening straight onto the rear concrete pickup apron.
- **Walkable interior layout (`8.98 × 7.98 m` clear shop, wide `>= 2.00 m` center aisle)**:
  - **West Paint-Mixing Counter & Colour Wall (`x = -4.20 .. -2.50, z = -1.80 .. +2.60`)**: long timber counter topped by a heavy steel **mechanical paint-can shaker**, brass key-cutting machine, and stacked rows of colourful paint cans along the west shelves.
  - **East Hardware & Pegboard Tool Wall (`x = +2.30 .. +4.35, z = -2.80 .. +2.60`)**: two double-sided timber hardware gondolas stocked with galvanized nail bins, plumbing pipes, red toolboxes, and a wall-wide pegboard display.
  - **North-East Lumber & Clapboard Bundle Rack (`x = +1.40 .. +4.20, z = -3.70 .. -2.60`)**: horizontal steel cantilever rack holding stacked cedar clapboards and pine 2×4s right beside the rear pickup door.
- **Exterior porch props & signs (`sign_panel`)**:
  - Prominent blank false-front **`sign_panel`** (`6.40 × 0.88 m`) framed in forest-green moulding across the upper false-front parapet (`y = 4.48, z = +4.32`).
  - Front porch merchandise (leaving a wide `2.20 m` clear entry straight to the front door!): stacked pallet of tan mortar & gravel bags (`x = -3.20, z = +5.05`), grounded **red steel wheelbarrow** (`x = +3.10, z = +5.15`), and a timber trash/broom barrel (`x = +1.70, z = +4.65`).

---

## Three things a player can use

1. **Mechanical Paint-Can Shaker** (`props/paint_shaker`, west counter at `-3.45, 1.05, +0.90`)
   - *When used*: `[E] Run Shaker` clamps a gallon tin and rattles the entire timber counter for `6 s` with a loud metallic shudder that makes nearby cans clink.
   - *Before You, After You*: On Saturday mornings, homeowners from `Glebe Cottages` stand by this counter comparing paint chips while the clerk mixes porch grey.
2. **Front Porch Red Wheelbarrow** (`props/wheelbarrow`, front-east porch at `+3.10, 0.04, +5.15`)
   - *When used*: `[E] Shove / Tip` tilts the steel tray with a dry wheel squeak (tethered by a short chain to the porch post so it clangs back if pulled too far).
   - *Before You, After You*: Morning delivery drivers stack fresh mortar bags onto the west pallet while the shopkeeper sweeps sawdust off the front planks.
3. **Rear Lumber Rack & Key Counter** (`props/key_cutter`, west counter at `-3.45, 1.02, -0.40`)
   - *When used*: `[E] Test Grinder` spins the brass key-cutting wheel with a sharp brief whine.
   - *Before You, After You*: Off-shift Wendwater hands stop in after `14:00` to pick up cedar clapboard patches and spare house keys before walking home.

---

## Sign & colours

- **Sign (`sign_panel`)**: `MILL STREET HARDWARE & PAINT` (blank cream false-front `sign_panel` `#f0ece0`, forest-green trim `#2f5642`, faded-ochre clapboard `#dfd6bf`).
- **Palette**: Faded-ochre clapboard `#dfd6bf`, forest-green trim/doors `#2f5642`, corrugated galvanized awning `#9ca3a9`, worn oak plank floor `#8a6943`, dark timber counter `#63482e`, wheelbarrow red `#be362c`, paint cans (blue `#396387`, yellow `#dfb128`, green `#3b704f`, terracotta `#b85838`), mortar bag tan `#c2ae8c`, steel `#40464d`, glass `#314652`, blank `sign_panel` `#f0ece0`.

Next: `staging/gemini/mill_hardware.py`.
