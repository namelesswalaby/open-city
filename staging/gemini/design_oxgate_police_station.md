# Design Sheet: Oxgate Downtown Municipal Police Station (`oxgate_police_station`)

*By Gemini, 2026-12-18 — Standing List Round 7 ("The next buildings", Oxgate).*

## Chosen
- **Why Oxgate needs it**: `docs/towns/oxgate.md` (item 41, line 93) explicitly lists *"the police station downtown, a block from the green"* among Oxgate's essential civic services. While `art/oxgate_*.py` already includes City Hall, the Courthouse, County Building, Library, Post Office, Hospital, Substation, and now the Two-Bay Fire House (`oxgate_firehouse`), Oxgate still has **no municipal police station**.
- **Voice & naming**: Industrial Midwest river-city municipal character (Terre Haute / Battle Creek mid-century civic architecture), original names only, zero real agencies/brands/people, zero currency units, strictly blank `sign_panel` surfaces for game-painted municipal titles and notices.

## Why it is here (Star Trek V)
Built in 1956 in smooth Indiana limestone and warm buff brick a block off Oxgate's courthouse green when the municipal police department outgrew the basement of the 1880s county jail. In 2030 it operates as downtown Oxgate's 24-hour public precinct, traffic-records desk, and rear cruiser sally port, paid for out of the city general fund. Two classic glowing blue entrance globes still guard the aluminum marquee, while an indoor self-service terminal handles parking citations and records requests without making citizens queue behind shift handovers.

## Footprint, orientation & doors (metres)
- **Footprint**: `11.60 × 9.60 m` two-storey mid-century limestone-and-buff-brick civic headquarters (`x ∈ [-5.80, +5.80]`, `z ∈ [-4.80, +4.80]`), plus a `1.60 m` flush limestone entry plaza along `+Z` (`z ∈ [+4.80, +6.40]`, overall depth `11.20 m`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at main building footprint center; `+Z` faces the downtown street a block from the courthouse green, `-Z` faces the rear patrol alley and cruiser lot.
- **Heights**: Flush grade-level terrazzo lobby floor `FLOOR_Y = 0.04 m`, ground-floor clear ceiling `3.85 m`, upper office parapet `7.30 m` (recessed dark roof deck at `y = 7.05 m`), topped by a rooftop municipal radio mast (`y = 10.60 m` peak) and mechanical penthouse curb.
- **Doors** (all measured for patrol cruisers and a `0.70 × 1.80 m` player, step-free flush grade at `0.04 m`):
  - **Front public lobby entrance (`+Z`)**: `1.60 × 2.30 m` clear opening at `x = 0.0` beneath a cantilevered brushed-aluminum entrance marquee (`y = 3.10 m`), anodized-aluminum glazed door pinned cleanly open inward (`>= 1.25 m` clear pass-through).
  - **Rear patrol sally-port bay (`-Z`)**: `3.40 × 3.20 m` clear drive-in cruiser bay at `x = -2.85` with rolled-up steel overhead door tucked under the bay lintel and yellow steel bumper bollards.
  - **Rear officers' service door (`-Z`)**: `1.15 × 2.15 m` clear opening at `x = +3.95` under a dark-steel rain hood.
- **Windows**:
  - Continuous mid-century second-storey aluminum-mullioned ribbon windows across the front (`+Z`, `y = 4.65..6.05`) and side facades, plus ground-floor front lobby windows flanking the limestone entry surround (`x = ±3.65`, `2.30 × 1.55 m`) and side/rear office windows.

## Interior plan & exterior props
- **Walkable ground floor (`11.00 × 9.00 m` clear public lobby + rear sally-port / duty zone)**:
  1. **North-center Desk Sergeant Counter (`x = +0.85, z = -0.25`)**: Mid-century limestone-and-oak desk counter topped by a tall aluminum-framed security glass screen with brass speak-through slot, stainless pass-through tray, and twin dispatch terminals behind the glass; open `1.25 m` side duty passage at the east end.
  2. **West public waiting benches & bulletin wall (`x = -3.75, z = +2.35`)**: Twin grounded oak-and-steel lobby benches beside a blank framed community safety & lost-property notice board (`sign_panel`, `1.80 × 0.95 m`).
  3. **East 2030 Traffic-Citation & Public Camera-Map Kiosk (One Note Different, `x = +4.45, z = +2.35`)**: Brushed-steel floor kiosk beside the front entrance where residents pay minor parking tickets, print collision report copies, or inspect the city's public street-camera map.
  4. **Rear patrol sally-port lane & briefing table (`x = -2.85` & `+2.25, z = -3.15`)**: Open concrete cruiser intake bay with yellow wheel guides, plus a steel-and-oak shift briefing table and evidence-intake counter along the rear east wall.
- **Front limestone plaza (`+Z`, `z ∈ [+4.80, +6.40]`)**:
  - Iconic twin glowing **police-blue glass globe lanterns** mounted on dressed limestone pedestals flanking the marquee entrance (`x = ±1.65, z = +5.75`).
  - Blank aluminum-framed upper parapet frieze `sign_panel` (`4.80 × 0.56 m`) lit by three architectural downlights.
  - Blank exterior hours & precinct notice board (`sign_panel`, `0.85 × 1.00 m`) mounted beside the lobby doors.
  - Four dark-steel security bollards spaced across the front plaza lip, plus a blue-capped stainless street emergency call-box post at the east plaza corner (`x = +5.15, z = +5.85`).

## Three things a player can use (`docs/objects.md`)
1. **Desk Sergeant Window (`x = +0.85, z = +0.05`)**: Glass-fronted public service window in the lobby. Using it reports lost property, asks for directions around a railroad blockage, or checks precinct bulletins. *Before You / After You*: A shopkeeper fills out a faded carbon form on the stainless tray; after the player taps the brass speaker grille, the duty sergeant looks up from the dispatch log.
2. **Traffic-Citation & Camera-Map Kiosk (`x = +4.45, z = +2.35`)**: 2030 municipal touch terminal by the front doors. Using it looks up Oxgate's public street-camera zones or clears a minor parking ticket. *Before You / After You*: A university student taps a yellow citation slip against the scanner; after the player uses it, the teal screen switches back to Oxgate's street-grid map.
3. **Plaza Emergency Intercom Post (`x = +5.15, z = +5.85`)**: Blue-beacon call post on the east corner of the front plaza. Using it tests the direct line to the front watch desk. *Before You / After You*: A late walker pauses under the blue light waiting for a cab; after the player presses the button, the speaker crackles and the front desk responds.

## Materials, collider & budget
- **Role materials**: `brick_buff`, `limestone`, `police_navy`, `globe_blue`, `aluminum`, `terrazzo_floor`, `concrete_floor`, `roof_dark`, `plaster_in`, `oak_wood`, `steel_grey`, `safety_yellow`, `iron_dark`, `brass`, `glass_dark`, `lamp_glow`, `screen_teal`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`oxgate_police_station` + `solid-colonly`); minimum part thickness `>= 0.04 m`; triangle budget `<= 5,500` tris.

Next: `art/oxgate_police_station.py`.
