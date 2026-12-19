# `oxgate_corner_bar` — 1912 Oxgate Neighborhood Corner Bar & Flat

**Town**: Oxgate (Residential neighborhood grid between Water Street and the highway)  
**Round**: Standing List Round 22 (4/4)  
**Canonical lore**: `docs/towns/oxgate.md:54` — *"The body of the town: one unbroken grid of single-family houses from Water Street to the highway, the oldest porch houses nearest downtown, small workers' bungalows to the north, a corner bar and a church every few blocks."*

## Already there

Checked `art/data/oxgate_*.json` (122 models), `docs/towns/oxgate.md`, and `mods/base/lore/city.md`:

- **Existing Oxgate neighborhood / hospitality models**: `oxgate_church_brick`, `oxgate_church_clapboard`, `oxgate_church_portico`, `oxgate_church_stone` (4 neighborhood churches), `oxgate_brewery`, `oxgate_gullys`, `oxgate_hotel`, `oxgate_house_old`, `oxgate_house_new`, `oxgate_flats_corner`, `oxgate_laundromat`.
- **Gap filled**: `docs/towns/oxgate.md:54` pairs *"a corner bar and a church every few blocks"* across Oxgate's residential grid; Oxgate has 4 churches but no neighborhood corner bar.

## Why it exists

Delivers the signature Midwest residential-intersection anchor (modeled on Terre Haute & Battle Creek brick corner taverns): a two-storey red-brick and Indiana-limestone chamfered-corner bar with a 45° open corner entrance, projecting vertical corner blade sign, overhanging 2nd-floor emerald-painted bay window, and a walkable mahogany-bar & pool-table interior.

## Size & siting

- **Overall footprint**: ~`14.5 × 11.4 × 8.7 m` (`x = -6.80 .. +7.70 m`, `z = -5.60 .. +5.80 m`, `y = 0.00 .. 8.70 m`).
- **Orientation**: `+Z` and `+X` are the two intersecting neighborhood streets, meeting at a `45°` chamfered `+X/+Z` corner entrance; `-Z` is the rear delivery alley with cellar keg hatch, stacked beer kegs, and open rear exit.
- **Massing**: `13.20 × 10.00 m` 2-storey red-brick building (`y = 0.00 .. 7.95 m` roof cornice, `8.65 m` stepped corner parapet & brick chimney) with a chamfered `3.40 m` diagonal `+X/+Z` corner face.

## Access, doors & interior

- **Step-free chamfered corner entrance (`+X/+Z` 45° face)**: Flush dark-concrete entry apron opening through a `1.50 × 2.35 m` unobstructed corner doorway under a pressed-tin corner header & transom.
- **Step-free rear alley exit (`-Z`, `x = -4.20 m`)**: Open `1.24 × 2.24 m` rear service door beneath a metal rain hood beside a slanted steel cellar keg bulkhead and stacked stainless beer kegs.
- **Walkable neighborhood tavern interior**: Dark oak plank floor (`y = 0.04 m`), long mahogany-and-brass front bar (`6.6 m`) with 6 red-vinyl chrome barstools, back-bar mirror & illuminated liquor shelves, three cozy red-vinyl oak booths along the `+Z` front windows, and a green-felt neighborhood pool table beneath a hanging pool-table lamp.

## Signs (blank `sign_panel`)

- **Projecting vertical 45° corner blade sign**: `0.80 × 2.75 m` double-sided blank `sign_panel` in a dark-emerald & gold-trimmed steel cabinet projecting diagonally from the `+X/+Z` corner (`y = 4.10 .. 7.10 m`).
- **Two storefront fascia signboards**: `5.60 × 0.56 m` blank `sign_panel` along the `+Z` storefront cornice and `4.20 × 0.56 m` blank `sign_panel` along the `+X` side-street storefront cornice.

## Parts & materials

- **Two parts**: `oxgate_corner_bar` (visible mesh) + `solid-colonly` (perimeter & chamfered walls leaving corner & rear doorways open, mahogany bar, booths, pool table, floor slab, alley keg bulkhead).
- **Role palette**: `brick` (warm 1912 Midwest red-clay brick), `limestone` (Indiana-limestone belt course, keystoned window lintels, sills & parapet coping), `tavern_green` (heritage deep-emerald wainscoting, bay window, fascia trim & sign frames), `cornice_bronze` (pressed-tin bracketed roof cornice & storefront trim), `copper` (weathered bay-window roof cap), `gold` (gilded neon-cabinet trim & brass bar footrail/tap tower), `mahogany` (front bar, back-bar cabinet & booth tables), `vinyl_red` (barstool tops & booth seating), `felt_green` (pool table felt), `floor_oak` (dark worn tavern floorboards), `chrome` (barstool bases & alley beer kegs), `iron` (storefront pilasters, sign brackets & cellar bulkhead), `glass` / `glass_amber` (2nd-floor sashes & warm tavern storefront transoms), `lamp` (back-bar glow, booth pendants & pool-table shade), `sign_panel` (blank corner blade & `+Z`/`+X` storefront fascia signboards).
