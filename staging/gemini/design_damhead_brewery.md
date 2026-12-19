# `damhead_brewery` — Damhead Midtown Brick Brewery & Rail-Trail Taproom

## Already there
Checked `mods/base/models/` (`damhead_*`, 20 models), `mods/base/lore/city.md` ("Damhead"), `docs/towns/damhead.md`, and `staging/gemini/models.md`:
- **Existing `damhead_*` models:** `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_church`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream` (HOLD), `damhead_library` (HOLD), `damhead_outlet`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern` (lakeside cedar tavern), `damhead_terraced_villa`, `damhead_water_office`.
- **Town plan (`docs/towns/damhead.md:44, 57`):** *"Midtown, converted industrial buildings, breweries, expensive apartments, public art and outdoor dining along the trail."*
- **Gap:** No Midtown converted industrial brick brewery exists for Damhead.

## Why it exists
Anchors Damhead's Midtown district along the rail-trail (`docs/towns/damhead.md:44, 57`): a 1910 red-brick industrial creamery/factory adapted into a 2030 craft brewery, taproom, and string-lit trailside beer garden.

## Size & Footprint
- **Overall footprint:** `18.6 × 15.8 m` (`x ∈ [-9.3, +9.3]`, `z ∈ [-6.2, +9.6]`), height `11.4 m` to the NW brick boiler smokestack (`+Z` rail-trail beer-garden front, `-Z` rear keg dock, origin on ground at middle `y = 0.00 m`).
- **Converted Brick Factory Hall (`x ∈ [-8.8, +8.8]`, `z ∈ [-4.8, +4.8]`):** `17.6 × 9.6 m` red-brick industrial warehouse with dressed limestone belt course & parapet coping (`5.85 m`), raised glazed factory clerestory roof monitor (`7.75 m`), tall black-steel multi-pane industrial windows, and an `11.4 m` square weathered brick smokestack on the NW corner.
- **Rail-Trail Beer Garden Patio (`+Z`, `z ∈ [+4.8, +9.2]`):** `17.6 × 4.4 m` concrete & cedar-slat outdoor dining terrace framed by low brick-and-steel planter walls, overhead steel string-light posts carrying warm festoon lights, 3 timber picnic tables, oak barrel tables, and a 4-loop trailside bike rack.

## Doors, Access & Interior
- **Step-free trail access (`FLOOR_Y = 0.04 m`):** Two wide open `3.60 × 2.85 m` glazed roll-up garage-style patio doors (`x = -2.20` and `x = +4.40`, `z = +4.80`) opening straight from the beer garden into the taproom, plus a flush `1.40 × 2.30 m` rear keg-delivery door (`x = -5.60, z = -4.80`) beneath a steel rain canopy.
- **Walkable taproom & visible brewhouse:** West brewhouse floor (behind low dark-steel safety rail) holding 4 gleaming stainless-steel conical fermenter tanks linked by copper piping; east live-edge oak & steel bar with brass 10-tap tower, 6 bar stools, blank chalkboard tap list, and 2 communal oak tables with benches under exposed steel roof trusses.

## Parts & Blank Signs
- **Parts (2):** `damhead_brewery` (visual mesh) + `solid-colonly` (walls, roof, smokestack, patio walls & pergola posts, picnic tables, bike rack, fermenter tanks, bar counter & tables; patio entrances, aisles and rear door open).
- **Blank `sign_panel` faces (no text):**
  1. Front stepped brick parapet brewery name board (`6.40 × 0.88 m`, `+Z`).
  2. Rail-trail beer-garden entry arch sign (`2.80 × 0.46 m`, `+Z`, at `x = +1.10, z = +9.10`).
  3. Interior behind-bar chalkboard tap list (`3.60 × 1.05 m`, `+Z`).
- **Triangle budget:** `<= 6,500` total (`<= 5,000` visual).
