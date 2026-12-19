# `damhead_medical_office` — Damhead Greenway Medical Office Pavilion

**Town**: Damhead (East of mile road, on the greenway loop beside the surviving farm barn)  
**Round**: Standing List Round 21 (2/4)  
**Canonical lore**: `docs/towns/damhead.md:46, 57, 61` — *"The farmland still shows... a surviving barn beside a medical office complex"* and *"a greenway loop for walkers and bikes... past the medical offices and the barn"*.

## Already there

Checked `art/data/damhead_*.json` (31 models), `docs/towns/damhead.md`, and `mods/base/lore/city.md`:

- **Existing Damhead models (31)**: `damhead_arts_hall`, `damhead_bait_shack`, `damhead_bakery`, `damhead_boardwalk_hotel`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_brewery`, `damhead_camp_cabin`, `damhead_canteen`, `damhead_church`, `damhead_city_hall`, `damhead_country_club`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_gallery`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream` (held), `damhead_library`, `damhead_marina_clubhouse`, `damhead_outlet`, `damhead_pavilion`, `damhead_pay_office`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Gap filled**: `docs/towns/damhead.md` explicitly places a medical office complex along the Damhead greenway loop beside the surviving barn, and none of the 31 Damhead models covers a clinic or medical office building.

## Why it exists

Anchors the eastern greenway loop with Hamilton County / Carmel municipal consistency: Indiana limestone, heritage brick, dark-bronze glazing, and a welcoming drive-under patient drop-off porte-cochère facing the access road with a matching greenway-facing rear trail entrance.

## Size & siting

- **Overall footprint**: ~`24.4 × 17.4 × 10.4 m` (`x = -12.20 .. +12.20 m`, `z = -7.60 .. +9.80 m`, `y = 0.00 .. 10.40 m`).
- **Orientation**: `+Z` is the patient drop-off porte-cochère & monument-sign front; `-Z` is the rear greenway trail entrance under a cantilevered bronze canopy.
- **Massing**: Two symmetrical 2-storey brick-and-Indiana-limestone clinical wings (`y = 0.00 .. 9.20 m` parapets) flanking a proud double-height dark-bronze glass curtain-wall central atrium (`y = 0.00 .. 10.10 m`), plus a louvered rooftop HVAC screen (`10.40 m`).

## Access, doors & interior

- **Drive-under patient drop-off porte-cochère (`+Z`, `z = +5.80 .. +9.60 m`)**: `3.80 m` clear drive-under height and `9.20 m` clear span between paired dressed-limestone piers, warm cedar soffit with recessed linear light strips, and step-free flush granite entry apron.
- **Step-free walk-through atrium**: Open `2.80 × 2.50 m` front sliding-glass entry portal (`+Z`) and open `2.40 × 2.40 m` rear greenway portal (`-Z`) connecting cleanly across a sunlit pale-travertine double-height lobby.
- **Ground-floor lobby fittings**: Warm cedar-and-limestone check-in reception desk (west), sage upholstered waiting benches & oak tables (east), indoor greenery planters, blank interior bronze directory board (`sign_panel`), and visible glass-and-bronze 2nd-floor atrium overlook balcony.

## Signs (blank `sign_panel`)

- **Porte-cochère fascia signboard**: `7.40 × 0.62 m` blank `sign_panel` in dark-bronze framing on the `+Z` drop-off canopy beam.
- **Freestanding limestone monument sign**: `2.20 × 1.10 m` double-sided blank `sign_panel` mounted on a dressed-limestone plinth at the front-west drive edge (`x = -8.60, z = +8.60 m`).
- **Interior atrium suite directory**: `1.80 × 1.20 m` blank `sign_panel` inside the lobby.

## Parts & materials

- **Two parts**: `damhead_medical_office` (visible mesh) + `solid-colonly` (wings, atrium side walls, porte-cochère piers, reception desk, waiting benches, floor slab, keeping `+Z`/`-Z` portals unobstructed).
- **Role palette**: `limestone` / `limestone_dark` (Indiana limestone ground base, piers, stringcourses & coping), `brick` (warm heritage-red 2nd-storey brick wings), `bronze` (architectural anodized dark-bronze curtain-wall mullions, canopies & rooftop louver screen), `cedar` (warm wood porte-cochère soffit & lobby reception desk), `travertine` (pale stone lobby floor & entry aprons), `glass` (double-height atrium & punched wing windows), `sage` (patient waiting-room upholstery), `planter_leaf` (indoor/entry landscaped boxwood planters), `oak` (waiting tables), `lamp` (porte-cochère soffit strips & atrium pendant rings), `sign_panel` (blank fascia, monument & directory signs).
