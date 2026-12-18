# Design: Damhead Works Board Gauge House & Water Office (`damhead_water_office`)

## Chosen

- **Town**: Damhead (`staging/gemini/town_damhead.md`, `docs/towns/damhead.md`, plus Round 1's `design_damhead_store.md` and Round 2's `design_damhead_tavern.md`).
- **Building**: **`damhead_water_office`** — **Damhead Waterworks Gauge House & Intake Office**, a compact `8.0 × 6.5 m` single-storey 1913 gritstone-and-concrete Works Board municipal gauge house (`52 m²`, `5.25 m` hipped slate roof peak with bronze weathervane/vent finial). Chosen as the **smallest** of Standing List Round 3's four buildings.
- **Access**: Completely step-free flush entry (`y = 0.04 m` quarry-tile/concrete floor) from the reservoir road apron (`+Z`) through an open `1.20 × 2.25 m` timber-framed front door under a cantilevered stone entrance hood, plus a `1.10 × 2.15 m` flush lakeside gauge-walk door on `-Z` leading straight toward the dam crest & shoreline (measured cleanly for the `0.70 × 1.80 m` player).
- **Voice & money**: Quiet working municipal-engineer voice matching Old Damhead; relative price phrasing only (no currency units).

---

## Why Damhead lacks it (argued from `town_damhead.md` and Rounds 1–2)

Round 1's `damhead_store` fixed the one-o'clock grocery cliff on Upper Street and Round 2's `damhead_tavern` gave Old Damhead's workers their own plain evening taproom. Yet `staging/gemini/town_damhead.md` points directly to the **one working Old Damhead institution that still has no building of its own**:

> *"the Works Board water engineers who watch the thirty-four-metre concrete dam (`base:reservoir_dam`)... the senior water engineer crosses them on foot heading for the `base:reservoir_dam` gauge house—neither side quite meeting the other's eye."* (`town_damhead.md`, "Who Damhead is for" & "Five small things")

> *"In dry summers, when the reservoir drops low enough to hint at old Lower Street's fulling-mill chimney below the water, water engineers sweat over intake gauges while tourists treat the shoreline like a beach."* (`town_damhead.md`, "What they complain about")

Every morning at `07:45`, Damhead's water engineers leave their duplexes and walk to the gauge house — and every dry August they post the reservoir drawdown level where both locals and lakefront condo owners can read it. Without a real stone Works Board gauge house & intake office near the dam abutment, the people who literally keep Port Accord's drinking water flowing have nowhere to log pressures, test water samples, store foul-weather oilskins, or post the morning spillway reading.

---

## Why it is here (Star Trek V)

Built in 1913 out of the same quarry-dressed gritstone used on the dam's wing walls when the reservoir flooded old Lower Street, the little office was paid for by the metropolitan Works Board to house the brass strip-chart level recorders, intake-valve handwheel controls, and chlorine sample bench. A century later in 2030, modern digital telemetry boxes sit bolted right beside the 1913 mahogany chart desk because the senior engineer refuses to trust a cloud dashboard when a spring thaw fills the spillway. The Works Board keeps the roof tight and the radiators hot out of the regional water rate, and Vane & Kettle's brokers hate it because its gritstone wall sits smack on the best dry view plot above the abutment and the Board will never sell.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Lake Road / dam approach, `-Y` in Blender); rear faces `-Z` (reservoir shoreline & dam crest walk, `+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `8.00 m` wide (`x = -4.00 .. +4.00`) × `6.50 m` deep (`z = -3.25 .. +3.25`), plus a `1.10 m` concrete apron along `+Z` (`z = +3.25 .. +4.35`) and a projecting stone-corbelled entrance canopy over the front doorway (`z = +3.25 .. +4.15`).
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m` (seats solidly on lakeside embankment grades).
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free worn concrete & slate-tile floor).
  - Outer walls: `0.36 m` thick coursed gritstone (`#8b8476`) with pale dressed-limestone corner quoins, plinth band (`y = 0.00 .. 0.80 m`), and continuous stone cornice eaves at `y = 3.45 m`.
  - Roof: low-pitched four-sided Welsh-slate hipped roof rising from `y = 3.45 m` eaves (overhanging `0.35 m` on all sides) to a flat copper-capped ridge at `y = 5.10 m`, crowned by a compact louvered copper cupola vent reaching `y = 5.65 m`.
- **Doors (measured for the `0.70 × 1.80 m` player)**:
  - **Front road door (`+Z`)**: centred at `x = -1.20, z = +3.25`, open `1.20 × 2.25 m` heavy painted-navy timber door pinned open inward (`clear >= 1.12 × 2.22 m`), flanked by a brass wall bulkhead lantern.
  - **Rear lakeside gauge-walk door (`-Z`)**: centred at `x = +1.40, z = -3.25`, open `1.10 × 2.15 m` flush steel-braced door leading straight out to the dam crest.
- **Windows**:
  - Tall arched/lintelled 6-pane municipal steel windows on the front east bay (`x = +1.70, z = +3.25`), both side walls (`x = ±4.00, z = 0.00`), and the rear reservoir-watch bay (`x = -1.50, z = -3.25`) so engineers can watch the water line straight from the chart desk.
- **Walkable interior layout (`7.28 × 5.78 m` clear room, `>= 2.10 m` straight-through route)**:
  - **North-West Reservoir Chart & Telemetry Desk (`x = -2.00, z = -1.95`)**: heavy oak map table spread with the 1913 drowned-village contour sheet, brass strip-chart level recorder drum under a glass case, and a modern dark-steel digital telemetry terminal bolted beside it.
  - **West Intake-Valve & Pressure Gauge Wall (`x = -3.35, z = +0.55`)**: vertical cast-iron standpipe rising from the floor with a bright red spoked cast-iron auxiliary shutoff wheel (`0.58 m` diameter), three round brass pressure dial gauges, and a steel clipboard rack.
  - **East Water-Sample Lab Bench & Sink (`x = +2.85, z = +0.40`)**: slate-topped work counter with stainless lab sink, rack of pale glass reservoir sample bottles, and a yellow oilskin coat locker in the SE corner (`x = +3.10, z = +2.40`).
- **Exterior public reservoir-level notice board (`sign_panel`)**:
  - Mounted cleanly on the front gritstone wall east of the doorway (`x = +1.70, y = 1.65, z = +3.30`) or on twin steel posts beside the front apron (`x = +2.85, z = +3.90`): a glazed municipal timber-and-steel notice cabinet with blank `sign_panel` (`1.20 × 0.80 m`) for daily reservoir level, turbidity, and spillway notices, plus a second blank stone fascia tablet (`sign_panel`, `2.20 × 0.36 m`) over the front doorway.

---

## Three things a player can use

1. **Cast-Iron Intake Valve Wheel & Pressure Wall** (`props/valve_wheel`, west wall at `-3.35, 1.15, +0.55`)
   - *When used*: `[E] Turn` gives a heavy metallic groan and makes the three brass dial needles twitch while a muffled hydro hum echoes through the floor slab (locked to a safety stop so nobody accidentally drains the town's drinking water, though a brass warning tag rattles loudly).
   - *Before You, After You*: Every morning at `08:00` and evening at `17:30`, the Damhead water engineer stands in front of the gauges for `45 s`, tapping the glass and logging numbers onto the clipboard.
2. **Drowned-Village Contour Map Table** (`props/map_table`, north-west window at `-2.00, 0.85, -1.95`)
   - *When used*: `[E] Inspect` tilts the camera slightly toward the 1913 survey chart showing old Lower Street and the submerged fulling-mill chimney beneath Damhead Water.
   - *Before You, After You*: When the reservoir drops in dry weather, the dam watchman leans over this table comparing the morning staff-gauge reading against the old chimney elevation.
3. **Front Gritstone Bench & Level Notice Board** (`street/bench`, front apron at `+1.70, 0.04, +3.75`)
   - *When used*: `[E] Sit` looks out toward Lake Road and the dam crest beneath the Works Board notice cabinet.
   - *Before You, After You*: Off-duty engineers unlace muddy rubber boots here after walking the spillway, and weekend walkers pause to read the reservoir depth figure before crossing the dam.

---

## Sign & colours

- **Sign (`sign_panel`)**: `WORKS BOARD · DAMHEAD GAUGE HOUSE · EST. 1913` (blank carved limestone header tablet `#f0ece0`, dark navy municipal notice cabinet `#23384e`, aged brass trim `#b89342`).
- **Palette**: Coursed gritstone `#8b8476`, dressed limestone `#cfc8b8`, Welsh slate roof `#3f464d`, weathered verdigris copper `#537d6d`, municipal navy door `#23384e`, cast iron `#2e3236`, valve red `#b8322a`, brass `#b89342`, oak map table `#7d5b3b`, glass `#354854`, quarry tile floor `#7a6e62`, blank `sign_panel` `#f0ece0`.

Next: `staging/gemini/damhead_water_office.py`.
