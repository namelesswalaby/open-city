# Design Sheet: Oxgate Two-Bay Neighborhood Fire House (`oxgate_firehouse`)

*By Gemini, 2026-12-18 — Standing List Round 6 ("The next buildings", Oxgate).*

## Chosen
- **Why Oxgate needs it**: `docs/towns/oxgate.md` (items 37, 46, and 105) explicitly requires **three neighborhood fire houses** across the districts divided by Oxgate's two railroads—*"one in each part of town the railroads divide (downtown, the university side, the east side north of the tracks), so no stopped train stands between an engine and a fire"*—and places the downtown station on Walnut at Fourth. While `art/oxgate_*.py` already covers City Hall, the Courthouse, County Building, Library, Post Office, Hospital, Arena, and Union Station, Oxgate still has **no fire house model**.
- **Voice & naming**: Industrial Midwest river-city municipal character (Terre Haute / Battle Creek tribute), original names only, zero real agencies/brands/people, zero currency units, strictly blank `sign_panel` surfaces for game-painted station numbers and names.

## Why it is here (Star Trek V)
Built in 1924 in hard-fired red brick and Indiana limestone during Oxgate's railroad-era expansion, when a twenty-minute freight stoppage on Main Street convinced the city council that every rail-divided quadrant needed its own two-bay engine house. In 2030 the city still runs all three brick houses round the clock on municipal fire taxes and a shared industrial mutual-aid fee from the Beepis cereal and glass works. The old brick hose-drying tower still stands out back, while the front watch desk now hosts a live crossing-gate preemption board so an engine company knows whether to take Mill Street's subway or the Water Street viaduct before the bay doors finish rolling up.

## Footprint, orientation & doors (metres)
- **Footprint**: `12.40 × 10.40 m` two-storey red-brick & Indiana-limestone fire station (`x ∈ [-6.20, +6.20]`, `z ∈ [-5.20, +5.20]`), plus a `1.80 m` concrete apparatus driveway apron along `+Z` (`z ∈ [+5.20, +7.00]`, overall depth `12.20 m`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at main building footprint center; `+Z` faces the street (e.g. Walnut Street), `-Z` faces the rear hose yard / alley.
- **Heights**: Flush grade-level concrete apparatus floor `FLOOR_Y = 0.04 m`, ground-floor apparatus bay clear height `4.15 m`, upper bunkroom cornice `7.20 m`, stepped center front parapet peak `7.85 m`, and a rear-east square brick hose-drying tower (`2.50 × 2.50 m`) rising to `9.95 m` with limestone cap and louvered roof vent.
- **Doors** (all measured for fire apparatus and a `0.70 × 1.80 m` player, step-free flush grade at `0.04 m`):
  - **Two front apparatus bays (`+Z`)**: `3.50 × 3.85 m` clear drive-in openings at `x = -3.35` and `x = +1.05`, topped by rolled-up fire-engine-red glazed sectional door panels tucked under dressed limestone keystone lintels and flanked by yellow steel bumper bollards and red flashing wall beacons.
  - **Front pedestrian watch-office door (`+Z`)**: `1.20 × 2.25 m` clear opening at `x = +4.65`, dark-green glazed timber/steel door pinned cleanly open inward (`>= 0.96 m` clear pass-through).
  - **Rear crew & hose-yard exit door (`-Z`)**: `1.20 × 2.15 m` clear opening at `x = +4.65` under a dark-iron rain hood and concrete pad.
- **Windows**:
  - Four tall upper-storey bunkroom sash windows across `+Z` (`y = 4.85..6.25`), plus side and rear apparatus-bay and bunkroom windows with Indiana limestone sills and lintels.

## Interior plan & exterior props
- **Walkable ground floor (`11.80 × 9.80 m` clear apparatus bays + watch alcove)**:
  1. **Dual full-depth concrete engine bays (`x ∈ [-5.60, +3.10]`)**: Painted yellow wheel-guide lane stripes on the concrete slab, heavy west-wall red-and-steel turnout-gear locker rack stocked with bunker coats and helmets, and a polished brass fire pole (`x = +2.55, z = -1.65`) descending cleanly from the upper bunkroom floor hatch (`y = 4.18 m`) to a circular rubber landing mat.
  2. **Rear hose-drying & SCBA air-pack bench (`x = -2.20, z = -4.55`)**: Heavy steel workbench, yellow compressed-air cylinder refill rack, and coiled tan canvas hose reels beside the hose-tower shaft.
  3. **East Watch Desk & 2030 Stopped-Train Crossing Preemption Board (One Note Different, `x = +4.55, z = +0.40`)**: Dispatcher watch desk with brass alarm gong and radio handset facing a wide glowing wall-mounted 2030 rail-crossing status panel showing green/amber/red track telemetry for Oxgate's First Railroad, Second Railroad, Mill Street subway, and Water Street viaduct.
- **Street front & apron (`+Z`, `z ∈ [+5.20, +7.00]`)**:
  - Blank limestone-framed upper parapet fascia `sign_panel` (`4.80 × 0.56 m`) for station name/number, lit by three gooseneck lamps.
  - Blank street-level notice & hydrant-flush schedule board (`sign_panel`, `0.85 × 1.00 m`) beside the watch-room door.
  - Classic fire-engine-red cast-iron street hydrant bolted onto the west apron corner (`x = -5.55, z = +6.30`) and a red municipal pull-alarm call box on a cast-iron post beside the watch entrance (`x = +5.65, z = +6.30`).

## Three things a player can use (`docs/objects.md`)
1. **Watch-Desk Rail-Crossing Preemption Board (`x = +4.55, z = -0.35`)**: 2030 wall-mounted crossing telemetry monitor behind the watch desk. Using it checks which railroad crossings in Oxgate are currently blocked by a freight train and recommends the fastest clear route. *Before You / After You*: The watch firefighter taps a stylus against the Mill Street subway indicator while sipping black coffee; after the player presses the status key, the First Railroad line pulses amber and highlights the Water Street viaduct bypass.
2. **Brass Fire Pole (`x = +2.55, z = -1.65`)**: Polished brass slide pole between the upper bunkroom hatch and the engine bay landing mat. Using it inspects or rings the adjacent turnout gong. *Before You / After You*: A crew member wipes brass polish along the lower shaft; after the player touches the gong switch, a short test chime echoes across the concrete bay.
3. **West Turnout-Gear Locker Rack (`x = -5.45, z = +0.50`)**: Open-grid steel bunker gear lockers lined with helmets, yellow-striped turnout coats, and rubber boots. Using it checks the station's active shift roster and apparatus readiness. *Before You / After You*: A firefighter checks the air gauge on a yellow SCBA pack; after the player inspects the rack, the shift chalkboard ticks ready.

## Materials, collider & budget
- **Role materials**: `brick_red`, `limestone`, `fire_red`, `dark_green`, `concrete_floor`, `apron_concrete`, `roof_dark`, `plaster_in`, `safety_yellow`, `oak_wood`, `steel_grey`, `hose_tan`, `iron_dark`, `brass`, `glass_dark`, `beacon_red`, `lamp_glow`, `screen_teal`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`oxgate_firehouse` + `solid-colonly`); minimum part thickness `>= 0.04 m`; triangle budget `<= 5,500` tris.

Next: `art/oxgate_firehouse.py`.
