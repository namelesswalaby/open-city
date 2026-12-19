# `damhead_church` — Damhead Church (1822, Upper Street)

## Already there
Checked `mods/base/models/` (`damhead_*`, 18 models), `mods/base/lore/city.md` ("Damhead", lines 618–644), `docs/towns/damhead.md`, and `staging/gemini/models.md`:
- **Existing `damhead_*` models:** `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_fine_dining_terrace`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream` (HOLD), `damhead_library` (HOLD), `damhead_outlet`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Lore & town plan (`mods/base/lore/city.md:625`, `docs/towns/damhead.md:7, 12, 44, 57, 97`):** *"Upper Street, the old part above the water line, as the historic heart, in brick and limestone with its church"* · *"Civic: Damhead Church (1822)."*
- **Gap:** No church exists for Damhead.

## Why it exists
The historic 1822 red-brick and Indiana-limestone church that anchors Upper Street above Damhead Water — the oldest surviving civic landmark from before the 1913 reservoir drowned Lower Street.

## Size & Footprint
- **Overall footprint:** `12.6 × 22.0 m` (`x ∈ [-6.3, +6.3]`, `z ∈ [-10.7, +11.3]`), height `18.9 m` to the brass steeple finial (`+Z` Upper Street front, `-Z` rear churchyard toward the reservoir, origin on ground at middle `y = 0.00 m`).
- **Nave:** `11.6 × 17.6 m` (`x ∈ [-5.8, +5.8]`, `z ∈ [-9.6, +8.0]`), dressed limestone plinth (`0.85 m`), red-brick walls with limestone corner quoins and moulded cornice (`eaves = 6.40 m`), pitched dark-slate gable roof (`ridge = 9.80 m`).
- **Engaged Front Bell Tower (`+Z`):** `4.6 × 4.6 m` (`x ∈ [-2.3, +2.3]`, `z ∈ [+6.2, +10.8]`), brick tower stage to `12.6 m` with limestone quoins & pedimented portal, white timber louvered belfry lantern (`12.6..15.2 m`), and tapered verdigris-copper steeple rising to `18.9 m`.

## Doors, Access & Interior
- **Step-free main entry (`+Z`):** Flush limestone plaza (`y = 0.04 m`) straight through open `1.80 × 2.55 m` tower double doors (navy leaves pinned open inside vestibule) and an open `2.00 × 2.80 m` inner nave archway into the sanctuary.
- **Rear churchyard door (`-Z`):** Flush step-free `1.20 × 2.25 m` north-east vestry door (`x = +3.60, z = -9.60`) opening onto a limestone pad.
- **Chancel stairs:** Two broad `4.00 m` limestone-edged steps (`0.18 m` rise each) ascending from the nave floor (`0.04 m`) to the raised chancel platform (`0.40 m`).
- **Walkable sanctuary interior:** Wide `2.00 m` burgundy center aisle runner flanked by 14 dark-walnut pews (7 per side), tall warm-amber arched windows (4 per side + chancel), raised chancel with communion table & altar cloth, walnut pulpit, brass lectern, north-wall walnut & brass pipe-organ case, exposed oak ceiling tie-beams, and 6 suspended brass chandeliers.
- **Exterior street fixtures:** Flanking limestone churchyard wing piers & low walls, front-west glazed oak notice cabinet, and front-east grounded oak-and-iron churchyard bench.

## Parts & Blank Signs
- **Parts (2):** `damhead_church` (visual mesh) + `solid-colonly` (walls, tower, roof slopes, chancel, pews, organ, exterior walls/bench/notice posts; doorways and aisles open).
- **Blank `sign_panel` faces (no text):**
  1. Tower portal carved limestone date/name tablet (`2.10 × 0.44 m`, `+Z`, centered over the entrance pediment).
  2. Front-west glazed churchyard notice board (`1.45 × 0.85 m`, `+Z`, at `x = -4.25, z = +9.85`).
- **Triangle budget:** `<= 7,500` total (`<= 6,000` visual).
