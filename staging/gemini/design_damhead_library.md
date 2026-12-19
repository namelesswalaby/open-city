# Design Sheet: Damhead Civic Public Library (`damhead_library`)

*By Gemini, 2026-12-18 — Standing List Round 7 ("The next buildings", Damhead).*

## Chosen
- **Why Damhead needs it**: `docs/towns/damhead.md` (lines 45, 48, 57) explicitly calls for a **public library** anchoring Damhead's civic campus and architectural identity (*"schools, a library, athletic fields and a landscaped median"*, *"a municipal obsession with architectural consistency"*). Damhead already has its bakery, ice cream parlor, tavern, grocery store, inn, spa, fine dining terrace, realty office, boathouse, bait shack, water office, and rescue house—yet **no public library**.
- **Voice & naming**: Wealthy Midwest county-seat & lake-suburb civic architecture, original names only, zero real brands/people, zero currency units, strictly blank `sign_panel` surfaces for game-painted signage.

## Why it is here (Star Trek V)
Built in 1998 in dressed Indiana limestone and warm heritage brick by Damhead's library board to replace the cramped reading room above the old Upper Street courthouse annex, then refitted in 2026 with a silent ground-floor archive table funded by the county historical society. In 2030 it serves retired doctors, remote commuters escaping home offices, high-schoolers off the civic-campus rail stop, and curious newcomers looking up where old drowned Lower Street used to sit before the 1913 dam filled the reservoir.

## Footprint, orientation & doors (metres)
- **Footprint**: `9.40 × 7.40 m` limestone-and-brick civic library (`x ∈ [-4.70, +4.70]`, `z ∈ [-3.70, +3.70]`), plus a `1.50 m` flush limestone front entry terrace along `+Z` (`z ∈ [+3.70, +5.20]`, overall depth `8.90 m`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at main building footprint center; `+Z` faces the civic campus / greenway promenade, `-Z` faces the rear book-van lane.
- **Heights**: Completely step-free flush terrazzo & oak floor `FLOOR_Y = 0.04 m`, limestone cornice `3.95 m`, hipped dark-slate roof ridge `5.30 m` topped by a raised daylight clerestory monitor (`y = 5.10..6.25 m`) running along the center ridge.
- **Doors** (all measured for a `0.70 × 1.80 m` player, step-free flush grade at `0.04 m`):
  - **Front civic entry (`+Z`)**: `1.50 × 2.30 m` clear opening at `x = 0.0` framed inside a projecting limestone portico, bronze-trimmed glazed library door pinned cleanly open inward (`>= 1.15 m` clear pass-through).
  - **Rear book-van receiving door (`-Z`)**: `1.10 × 2.15 m` clear opening at `x = -2.85` under a dark-bronze rain hood and concrete roll-in pad.
- **Windows**:
  - Twin tall front reading-room windows flanking the limestone entry portico (`+Z`, `x = ±3.00`, `2.00 × 2.05 m`) with limestone sills and mullions.
  - Tall west and east reading windows (`x = ±4.70, z = 0.0`, `2.40 × 1.95 m`) and rear stack window (`-Z`, `x = +1.85`, `2.20 × 1.50 m`).

## Interior plan & exterior props
- **Walkable interior (`8.84 × 6.84 m` clear, `>= 1.80 m` open aisles)**:
  1. **North-west oak circulation & reference desk (`x = -2.05, z = -1.75`)**: Paneled white-oak service desk with pale limestone counter, twin staff monitors, green banker's lamp, and wheeled wooden book-return truck.
  2. **East double-sided oak book stacks (`x = +1.70` and `x = +3.35`, `z = -0.35`)**: Two rows of tall oak library shelving stocked with colourful cloth-bound books (deep navy, burgundy, forest green, ochre) with a `1.00 m` walkable stack aisle between them.
  3. **West sunlit reading table & chairs (`x = -2.55, z = +1.45`)**: Heavy oak library reading table with twin emerald-shade banker's lamps and four grounded wooden chairs beside the front-west window.
  4. **2030 Silent Self-Check & Drowned-Valley Archive Table (One Note Different, `x = +0.15, z = +1.35`)**: Low brushed-bronze and glass horizontal touch table near the main doors where patrons silently check out books (no beeps allowed!) or browse pre-1913 survey overlays of Lower Street under Damhead Water.
- **Front limestone terrace (`+Z`, `z ∈ [+3.70, +5.20]`)**:
  - Projecting Indiana limestone portico pilasters and entablature holding a blank limestone-framed frieze `sign_panel` (`4.20 × 0.48 m`) flanked by twin bronze architectural sconces.
  - Blank glass-front community lecture & hours board (`sign_panel`, `0.78 × 0.96 m`) mounted beside the portico.
  - Grounded forest-green & bronze 24-hour **Book Return Drop Box** (`x = +3.55, z = +4.55`) on the east terrace.
  - Grounded limestone-and-cedar reading bench (`x = -3.15, z = +4.55`) on the west terrace.

## Three things a player can use (`docs/objects.md`)
1. **Drowned-Valley Archive & Self-Check Table (`x = +0.15, z = +1.35`)**: 2030 silent glass touch-table near the entrance. Using it checks out a book or overlays the 1912 Lower Street map onto today's reservoir shoreline. *Before You / After You*: A retired engineer traces the old fulling-mill road across the glass; after the player taps the date slider, the submerged streets light up in soft teal contours.
2. **Oak Circulation & Reference Desk (`x = -2.05, z = -1.75`)**: Main librarian counter under the clerestory light. Using it asks for local county history, newspapers, or study-room reservations. *Before You / After You*: The head librarian stamps due slips onto a wooden book truck; after the player speaks, she slides a laminated map folder across the limestone top.
3. **Exterior 24-Hour Book Return Drop (`x = +3.55, z = +4.55`)**: Heavy bronze-trimmed steel book return chute on the east terrace. Using it drops a borrowed book through the spring flap. *Before You / After You*: A walker heading to the evening concert drops two paperbacks into the slot; after the player lifts the handle, a muffled padded thud echoes inside the bin.

## Materials, collider & budget
- **Role materials**: `brick_warm`, `limestone`, `roof_slate`, `bronze_dark`, `terrazzo_floor`, `oak_floor`, `plaster_in`, `oak_wood`, `book_navy`, `book_burgundy`, `book_green`, `book_ochre`, `banker_green`, `dropbox_green`, `brass`, `glass_dark`, `lamp_glow`, `screen_teal`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`damhead_library` + `solid-colonly`); minimum part thickness `>= 0.04 m`; triangle budget `<= 4,000` tris.

Next: `art/damhead_library.py`.
