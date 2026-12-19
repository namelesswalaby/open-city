# Damhead Reservoir Marina Clubhouse (`damhead_marina_clubhouse`)

## Already there
- **Existing models (`mods/base/models/damhead_*` — 22 total)**: `damhead_arts_hall`, `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_brewery`, `damhead_church`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream` (HOLD), `damhead_library`, `damhead_outlet`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Town plan (`docs/towns/damhead.md:7, 33, 44, 57, 102, 106`)**: Damhead's 8:30 rail-trail walk ends at *"the marina and the sunset overlook facing west across the water"* alongside private reservoir docks and the public beach. `damhead_boathouse` is a rowing-club boat shed; no marina clubhouse / harbor master pavilion exists yet.

## Why it exists
The lakeside destination anchoring Damhead Reservoir's marina and sunset overlook: a crisp Hamilton-County coastal-shingle and Indiana-limestone two-storey yacht clubhouse with a harbor master's glazed lantern cupola, walkable ground-floor ship's store, and a walkable upper cedar sunset observation deck reached via an exterior lakeside staircase.

## Size and layout
- **Overall bounds**: ~`20.4 × 15.6 × 10.7 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` rail-trail & marina arrival plaza, `-Z` reservoir waterfront promenade & sunset overlook.
- **Two-storey Clubhouse Core (`x = -7.8..+7.8`, `z = -4.2..+4.2`, `15.6 × 8.4 m`)**:
  - **Ground Floor (`y = 0.04..3.50 m`)**: dressed Indiana-limestone walls (`0.36 m`) with large multi-pane white-trimmed storefront windows overlooking both the arrival plaza and the reservoir, step-free flush cedar-plank veranda deck (`+Z` and `-Z`), open `2.20 × 2.55 m` glazed navy double doors on BOTH `+Z` (trail arrival) and `-Z` (waterfront deck) creating a clean walk-through breeze hall!
  - **Walkable Interior (`FLOOR_Y = 0.04 m`)**: bleached oak floor, L-shaped mahogany & marble Harbor Master / Marina Ship's Store counter with brass bell & blank slip-status board (`sign_panel`), nautical gear shelves (folded life jackets, coiled dock lines), and lakeside lounge seating.
  - **Upper Sunset Lounge (`y = 3.50..6.70 m`)**: slate-blue/coastal-grey clapboard siding with crisp white corner boards & maritime transom windows, surrounded on the waterfront (`-Z`) and east (`+X`) by a **walkable covered upper cedar sunset overlook veranda** (`2.6 m` deep) with white turned posts, nautical railing, and wooden Adirondack/deck lounge chairs!
  - **Roof & Harbor Master's Cupola (`y = 6.70..10.70 m`)**: pitched charcoal-slate gable roof (ridge along X at `y = 8.75 m`) with overhanging white eaves, crowned by a centered octagonal glazed **Harbor Master's Lantern Cupola** (`y = 8.40..10.70 m`) with glowing warm beacon glass, verdigris-copper spire cap & brass weathervane!
- **Walkable Exterior East Cedar Stair (`x = +7.8..+9.8`, `z = -4.2..+2.8`)**:
  - Wide `1.35 m` exterior white-railed cedar staircase with smooth ramp collider ascending from the arrival plaza up to the `y = 3.54 m` upper sunset overlook deck.
- **Waterfront Promenade Details (`-Z`, `z = -7.6..-4.2`)**:
  - Timber boardwalk apron with timber fender bollards, cast-iron mooring cleats, red-and-white life-ring buoy mounted on a dockside post, and a tall white-painted marina flagpole flying a navy-and-gold burgee!

## Signs (blank)
- `sign_panel` 1: `4.40 × 0.50 m` navy-framed marina clubhouse fascia signboard centered on the front `+Z` portico gable (`y = 3.68 m`).
- `sign_panel` 2: `3.60 × 0.44 m` waterfront fascia signboard centered on the `-Z` upper sunset veranda beam (`y = 6.72 m`).
- `sign_panel` 3: `1.40 × 0.90 m` harbor-slip / weather notice board mounted inside the front veranda beside the main doorway.

## Parts and checks
- **2 parts**: `damhead_marina_clubhouse` (visual mesh) + `solid-colonly` (limestone/clapboard walls with open front & rear walk-through doors, ground & upper cedar decks, exterior stair ramp collider, posts, railings, roof & cupola).
- **Views to check**: front (`+Z`) limestone ground floor, coastal-blue upper clapboard, white-trimmed colonnade veranda, blank front gable signboard, octagonal glowing harbor lantern cupola, and east exterior stair; back (`-Z`) timber lakeside boardwalk, mooring cleats, life-ring buoy, marina flagpole, walkable upper sunset terrace with lounge chairs, and waterfront signboard.
