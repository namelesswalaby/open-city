# Design Sheet: Tolvermill Rural Post Office & Parcel Vestibule (`mill_post_office`)

*By Gemini, 2026-12-18 — Standing List Round 6 ("The next buildings", Tolvermill / Mill Village).*

## Chosen
- **Why Tolvermill needs it**: `staging/gemini/town_mill.md` establishes Tolvermill (`base:mill_falls`) as an active three-shift river village for Wendwater Laboratories hands (`05:40`, `13:40`, `21:40` coaches), retirees, and Main Street shopkeepers. Tolvermill already has its general store, cafe, laundromat, garage, pharmacy, church, works shelter, pub, hardware store, clinic, firehouse, and barber—yet has **no post office** (unlike Stanehollow and Oxgate). Shift workers complain that nothing stays open past their shift change, making a small Midwest rural post office with an always-open 24-hour PIN parcel locker bay the exact civic piece Tolvermill lacks.
- **Voice & naming**: Midwest working river-village character, original names only, zero real agencies/brands/people, zero currency units, strictly blank `sign_panel` surfaces for game-painted signage.

## Why it is here (Star Trek V)
Built in 1938 in warm red brick and Indiana limestone on a narrow Main Street lot across from the Village Green to replace the corner mail desk inside `Rendle's General Store`. In 2030 the regional postal authority kept the branch open only after Wendwater Laboratories co-funded a 24-hour self-service parcel locker bank inside the front lobby so three-shift workers could collect deliveries after `18:00` without driving into Oxgate. One full-time postmistress works the oak counter weekdays, while the steel lockers hum round the clock under a single low-watt lobby lamp.

## Footprint, orientation & doors (metres)
- **Footprint**: `7.60 × 6.40 m` enclosed brick-and-limestone building (`x ∈ [-3.80, +3.80]`, `z ∈ [-3.20, +3.20]`), plus a `1.30 m` flush concrete/limestone front apron along `+Z` (`z ∈ [+3.20, +4.50]`, overall depth `7.70 m`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at building footprint center; `+Z` faces Main Street / Village Green, `-Z` faces the rear carrier lane.
- **Heights**: Completely step-free flush terrazzo floor `FLOOR_Y = 0.04 m`, eaves cornice `3.60 m`, low hipped dark-slate roof ridge `4.95 m` topped by a small white-trimmed wooden vent cupola (`5.75 m` peak).
- **Doors** (all measured for a `0.70 × 1.80 m` player, step-free flush grade at `0.04 m`):
  - **Front customer lobby door (`+Z`)**: `1.30 × 2.25 m` clear opening at `x = 0.0`, deep postal-navy wood door with upper glass lite pinned cleanly open inward (`>= 1.00 m` clear pass-through).
  - **Rear carrier loading door (`-Z`)**: `1.10 × 2.15 m` clear opening at `x = -2.10`, painted steel service door under a dark-iron rain hood and concrete roll-in pad.
- **Windows**:
  - Twin tall front 6-pane sash windows flanking the limestone entry surround (`+Z`, `x = ±2.35`, `1.20 × 1.55 m`) with limestone sills and keystone lintels.
  - West and east side windows (`x = ±3.80, z = -0.35`, `1.40 × 1.35 m`) and wide rear sorting-room window (`-Z`, `x = +1.35`, `1.80 × 1.25 m`).

## Interior plan & exterior props
- **Walkable interior (`7.08 × 5.88 m` clear, `>= 2.00 m` open central lobby)**:
  1. **North-west oak postal service counter & brass grille (`x = -1.15, z = -0.75`)**: Classic paneled oak service counter topped with pale limestone, brass-bar service screen with open teller pass-through, digital parcel scale, and a `1.15 m` rear passage to the sorting table and canvas mail-sack hamper along `-Z`.
  2. **West bronze PO box wall & center writing desk (`x = -3.28, z = +1.05` and `x = -0.85, z = +1.15`)**: Oak-framed bank of classic brass lockboxes recessed along the west lobby wall, paired with a grounded oak writing desk holding blank slip bins and a brass pen stand.
  3. **East 2030 24-Hour Shift-Worker PIN Parcel Locker Bay (One Note Different, `x = +3.12, z = +0.55`)**: Postal-blue and brushed-steel modular locker bank with glowing teal status strip and badge/PIN keypad, letting shift hands pick up deliveries before the `05:40` or after the `21:40` coach.
- **Front apron & facade (`+Z`)**:
  - Dressed limestone entry portico frame topped by a blank limestone-framed fascia `sign_panel` (`3.80 × 0.44 m`) and flanked by twin wall-mounted brass lanterns.
  - Blank exterior hours & community notice board (`sign_panel`, `0.72 × 0.90 m`) mounted beside the front entry.
  - Classic postal-blue steel curbside mail collection box (`x = +2.85, z = +3.95`) on four short grounded legs on the east apron.
  - Tall aluminum flagpole (`5.50 m` high with brass finial sphere) mounted on a dressed limestone plinth at the west corner of the apron (`x = -3.25, z = +3.95`).

## Three things a player can use (`docs/objects.md`)
1. **Curbside Blue Mail Collection Box (`x = +2.85, z = +3.95`)**: Classic steel drop box on the front sidewalk apron. Using it pulls the chute handle to drop a letter or check the next pickup time. *Before You / After You*: A retiree checks her envelope seal before pulling the iron flap; after the player drops mail in, the heavy chute clunks shut.
2. **Oak Postal Counter & Scale (`x = -1.15, z = -0.55`)**: Main teller window inside the lobby. Using it weighs a parcel, buys stamps, or checks general delivery. *Before You / After You*: The postmistress stamps a stack of bills behind the brass bars; after the player sets a box on the scale, the readout clicks steady and prints a slip.
3. **24-Hour Shift-Worker Parcel Locker (`x = +3.12, z = +0.55`)**: 2030 automated locker bank along the east lobby wall. Using it enters a pickup PIN or taps a badge to pop an assigned steel door. *Before You / After You*: A Wendwater technician in a windbreaker pulls a brown box from a mid-tier bay and shuts it; after the player taps the keypad, a bay LED switches from teal to green with a crisp latch click.

## Materials, collider & budget
- **Role materials**: `brick_red`, `limestone`, `roof_slate`, `trim_cream`, `postal_navy`, `mailbox_blue`, `terrazzo_floor`, `plaster_in`, `oak_wood`, `canvas_tan`, `steel_locker`, `steel_pole`, `brass`, `iron_dark`, `glass_dark`, `lamp_glow`, `screen_teal`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`mill_post_office` + `solid-colonly`); minimum part thickness `>= 0.036 m`; triangle budget `<= 3,500` tris.

Next: `art/mill_post_office.py`.
