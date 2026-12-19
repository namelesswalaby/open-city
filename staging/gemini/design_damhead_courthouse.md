# `damhead_courthouse` — Damhead Historic County Courthouse (1878, Upper Street)

## Already there
Checked `mods/base/models/` (`damhead_*`, 19 models; `oxgate_courthouse` = `50.1 × 36.1 × 40.4 m`), `mods/base/lore/city.md` ("Damhead"), `docs/towns/damhead.md`, and `staging/gemini/models.md`:
- **Existing `damhead_*` models:** `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_church`, `damhead_fine_dining_terrace`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream` (HOLD), `damhead_library` (HOLD), `damhead_outlet`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Town plan (`docs/towns/damhead.md:7, 44, 57, 76, 104`):** *"Damhead is the county seat: a courthouse square at its heart, the old shops round it, the county's offices."* · *"the old courthouse, now that the Stewardship's Ledger judges, kept as a wedding venue and museum that still flies the county flag."*
- **Gap:** No county courthouse exists for Damhead.

## Why it exists
The stately 1878 Indiana-limestone and heritage-brick county courthouse anchoring Damhead's Upper Street Courthouse Green — sized authentically to a prosperous county-seat square (`~26 × 22 × 26.8 m`, clearly county-seat scale while compact next to Oxgate's `50 × 36 m` Beaux-Arts courthouse), now serving as a historic museum and wedding hall flying the county flag.

## Size & Footprint
- **Overall footprint:** `26.4 × 22.8 m` (`x ∈ [-13.2, +13.2]`, `z ∈ [-10.8, +12.0]`), height `26.8 m` to the county flagpole finial (`+Z` Upper Street front, `-Z` Courthouse Green concert lawn, origin on ground at middle `y = 0.00 m`).
- **Main Courthouse Block:** `25.0 × 17.0 m` (`x ∈ [-12.5, +12.5]`, `z ∈ [-8.5, +8.5]`) with central projecting pavilions (`10.4 × 19.6 m`), rusticated Indiana-limestone ground floor (`y = 0..4.40 m`), red-brick upper courtroom storey (`y = 4.40..9.20 m`) with dressed-limestone pilasters & quoins, classical cornice, and smooth hipped Welsh-slate roof (`ridge = 13.0 m`).
- **Front 4-Column Portico (`+Z`):** `10.4 × 2.8 m` (`z = +8.5..+11.3`), four dressed-limestone columns supporting a classical entablature & triangular pediment (`11.6 m`).
- **Central Clock Tower, Copper Cupola & Flagpole:** `6.2 × 6.2 m` limestone tower (`y = 9.8..16.2 m`) with four glowing cream-and-gold clock faces, open bell lantern (`16.2..19.2 m`) with bronze bell, smooth tapered verdigris-copper dome cupola (`19.2..22.6 m`), and brass flagpole (`26.8 m`) flying a navy-and-gold county flag.

## Doors, Access, Stairs & Interior
- **Step-free front & rear entries (`FLOOR_Y = 0.04 m`):** Flush limestone plaza through open `2.40 × 2.85 m` bronze-framed front double doors (`x = 0, z = +8.5`) and open `2.00 × 2.65 m` rear concert-green doors (`x = 0, z = -9.8`).
- **Interior stair:** Grand walnut ceremonial stair in the east hall rising toward the closed upper courtroom storey (`FLOOR2_Y = 4.40 m`).
- **Walkable ground floor:** Cross-axial marble rotunda with 4 interior limestone piers and brass chandeliers; west Drowned Valley / 1913 Dam museum gallery with twin oak-and-glass vitrines & blank wall exhibit boards; east reception desk & wedding hall.
- **Exterior green fixtures:** Twin bronze civic globe lamp posts flanking the portico, front-west glazed events notice cabinet, and front-east grounded limestone-and-oak bench.

## Parts & Blank Signs
- **Parts (2):** `damhead_courthouse` (visual mesh) + `solid-colonly` (walls, portico columns, hipped roof, tower, rotunda piers, stair, vitrines, reception desk, lamp posts, bench & notice cabinet; doorways and cross-axis aisles open).
- **Blank `sign_panel` faces (no text):**
  1. Front portico entablature carved courthouse frieze (`6.80 × 0.72 m`, `+Z`).
  2. Front-west Courthouse Green events notice board (`1.60 × 0.90 m`, `+Z`, at `x = -8.6, z = +10.4`).
  3. Two interior west-gallery museum exhibit panels (`1.80 × 1.05 m`, `+X`).
- **Triangle budget:** `<= 9,500` total (`<= 7,800` visual).
