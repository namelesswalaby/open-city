# Design Sheet: Stanehollow General Store, Butcher & Lunch Counter (`stanehollow_store`)

*By Gemini, 2026-12-18 — Standing List Round 6 ("The next buildings", Stanehollow).*

## Chosen
- **Why Stanehollow needs it**: Stanehollow already has its chapel, pub, railway and quarry stations, works shops, village hall, post office, garage, schoolhouse, and feed mill (`art/stanehollow_*.py`), yet **no village grocery or general store**. Both Damhead (`damhead_store`) and Tolvermill (`mill_store`) have working general stores; Stanehollow's quarry hands, hill farmers, and commuters need a daily store for milk, bread, fresh butcher cuts, hardware odds, and packed noon lunches without driving out of the valley.
- **Voice & naming**: Midwest limestone-quarry and farming-village character, original names only, zero real brands/people, zero currency units, strictly blank `sign_panel` surfaces for game-painted signage.

## Why it is here (Star Trek V)
Built in 1898 right across from the quarry haul road out of coursed local Stanehollow limestone up to the window sills and painted clapboard timber above, with a false-front parapet facing Station Street. In 2030 it operates as a member-owned rural grocery and butcher counter supported by the county farm co-op and a steady weekday lunch trade from the quarry crusher and rail yards. Quarry crews tap their shift fobs at the front counter for thermos refills and wrapped roast-beef sandwiches billed on Friday, keeping the aisles stocked at town prices instead of highway markups.

## Footprint, orientation & doors (metres)
- **Footprint**: `8.40 × 7.00 m` enclosed limestone-and-clapboard store (`x ∈ [-4.20, +4.20]`, `z ∈ [-3.50, +3.50]`), plus a full-width `1.50 m` covered timber front porch along `+Z` (`z ∈ [+3.50, +5.00]`, overall depth `8.50 m`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at the main building footprint center; `+Z` faces Station Street, `-Z` faces the rear supply alley.
- **Heights**: Completely step-free flush timber floor `FLOOR_Y = 0.04 m`, eaves `3.55 m`, dark forest-green standing-seam gable roof ridge `5.10 m` (ridge along `Z`) tucked behind a `5.15 m` stepped false-front wooden parapet on `+Z`.
- **Doors** (all measured for a `0.70 × 1.80 m` player, step-free flush grade at `0.04 m`):
  - **Front customer entry (`+Z`)**: `1.30 × 2.25 m` clear opening at `x = 0.0`, forest-green half-glazed timber door pinned cleanly open inward (`>= 1.00 m` clear pass-through).
  - **Rear delivery & butcher dock door (`-Z`)**: `1.20 × 2.15 m` clear opening at `x = +2.35`, painted steel service door under a dark-iron rain hood and concrete roll-in pad.
- **Windows**:
  - Twin wide front 4-pane storefront display windows flanking the entry (`+Z`, `x = ±2.55`, `1.85 × 1.35 m`) with dressed limestone sills.
  - West and east side windows (`x = ±4.20, z = -0.45`, `1.45 × 1.20 m`) and rear butcher-prep window (`-Z`, `x = -1.65`, `1.60 × 1.20 m`).

## Interior plan & exterior props
- **Walkable interior (`7.84 × 6.44 m` clear, `>= 1.80 m` open aisles)**:
  1. **North-west butcher & quarry-lunch deli counter (`x = -1.75, z = -2.05`)**: Slanted glass refrigerated meat and cheese case stocked with butcher-paper parcels and cheddar wheels, heavy oak chopping block, stainless slicer, hot coffee urn, and blank overhead deli board (`sign_panel`, `2.40 × 0.65 m`).
  2. **Center grocery gondola & bulk barrels (`x = +0.25, z = +0.15`)**: Double-sided wooden shelving unit stocked with canned goods, flour bags, and produce crates, plus twin banded oak barrels near the front west display window.
  3. **East 3-door dairy & beverage reach-in cooler (`x = +3.45, z = -0.45`)**: Stainless-and-glass reach-in cooler lit warm white inside with stocked milk jugs and soda rows.
  4. **South-west checkout counter & 2030 Quarry-Tab Tap Terminal (One Note Different, `x = -2.55, z = +1.75`)**: Oak checkout counter with brass register and glowing teal county-quarry/co-op shift-tab reader where crews tap their badge for noon lunches and settle up on payday.
- **Covered front porch (`+Z`, `z ∈ [+3.50, +5.00]`)**:
  - Four chamfered cedar porch posts with knee braces holding a sloped standing-seam forest-green porch roof.
  - Blank false-front main fascia `sign_panel` (`5.20 × 0.62 m`) framed in forest green above the porch roof, lit by three gooseneck porch lamps.
  - Blank porch specials & shift-notice board (`sign_panel`, `0.86 × 1.05 m`) beside the doorway.
  - Slatted wooden produce display crate (red apples and squash) + grounded oak porch bench on the west porch; white cold-drink/ice chest + stacked firewood rack on the east porch.

## Three things a player can use (`docs/objects.md`)
1. **Butcher & Quarry-Lunch Deli Case (`x = -1.75, z = -2.05`)**: Refrigerated glass deli counter in the north-west corner. Using it orders a hot wrapped lunch-bucket sandwich or fresh local cheddar cut. *Before You / After You*: A quarry loader leans over the glass asking for extra mustard on rye; after the player orders, the clerk tears a sheet of butcher paper and rings the brass bell.
2. **Quarry-Tab Tap Terminal & Checkout (`x = -2.55, z = +1.75`)**: 2030 co-op and shift-payroll tap reader beside the brass register. Using it checks today's valley produce stock or taps a tab receipt. *Before You / After You*: A farmer drops a jar of honey on the oak counter and taps her card; after the player taps, the teal screen flashes settled and prints a short paper stub.
3. **Porch Produce Crate & Bench (`x = -2.65, z = +4.25`)**: Slatted harvest display bin and oak bench under the front porch roof. Using it picks up fresh orchard apples or sits under the porch overhang out of quarry dust and rain. *Before You / After You*: Two retired stonemasons sit sharing paper cups of urn coffee; after the player grabs an apple, the clerk slides a fresh crate up from the side.

## Materials, collider & budget
- **Role materials**: `limestone_quarry`, `clapboard_cream`, `forest_green`, `roof_green`, `porch_wood`, `oak_floor`, `plaster_in`, `oak_wood`, `deli_white`, `stainless`, `ice_white`, `apple_red`, `squash_org`, `can_blue`, `can_gold`, `cheese_yel`, `glass_dark`, `iron_dark`, `brass`, `lamp_glow`, `screen_teal`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`stanehollow_store` + `solid-colonly`); minimum part thickness `>= 0.036 m`; triangle budget `<= 4,000` tris.

Next: `art/stanehollow_store.py`.
