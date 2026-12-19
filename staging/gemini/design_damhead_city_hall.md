# Damhead City Hall (`damhead_city_hall`)

## Already there
- **Existing models (`mods/base/models/damhead_*` — 24 total)**: `damhead_arts_hall`, `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_brewery`, `damhead_church`, `damhead_country_club`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream` (HOLD), `damhead_library`, `damhead_marina_clubhouse`, `damhead_outlet`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Town plan (`docs/towns/damhead.md:44, 57`)**: Damhead's City Centre along the rail-trail includes *"the performing arts hall, ornamental fountains, underground parking, luxury flats and **the municipal offices**"*. `damhead_courthouse` is Upper Street's 1878 historic county-seat museum/wedding hall; no City Centre municipal hall exists yet.

## Why it exists
The gleaming Carmel-style Neoclassical municipal hall facing Damhead's City Centre fountain plaza — pairing a rusticated Indiana-limestone base with warm red-brick council floors, a four-column limestone front loggia, and an octagonal limestone-and-gilded-dome civic lantern tower flying the municipal flag.

## Size and layout
- **Overall bounds**: ~`24.8 × 17.8 × 16.4 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` City Centre fountain-plaza front, `-Z` civic parking & staff rear.
- **Three-Storey Civic Hall Massing (`x = -11.4..+11.4`, `z = -6.2..+5.8`, `22.8 × 12.0 m`)**:
  - Rusticated pale Indiana-limestone ground floor (`y = 0.04..4.00 m`) with incised horizontal stone courses, bronze-framed civic windows, and heavy limestone belt cornice.
  - Warm red-brick upper municipal & council floors (`y = 4.00..10.20 m`) framed by monumental two-storey limestone pilasters, keystoned multi-pane council windows, classical projecting limestone dentil cornice (`y = 10.20 m`), and a steep hipped dark-slate roof (`y = 10.20..12.60 m`).
  - **Centered Octagonal Limestone & Gilded-Dome Civic Lantern (`y = 12.20..16.40 m`)**: square limestone clock-drum base (`y = 12.20..13.45 m`) with four glowing civic clock faces, 8-column warm-lit open lantern drum (`y = 13.45..14.65 m`), smooth two-tier **gilded-gold dome**, and brass flagpole flying Damhead's navy-and-gold municipal banner (`y = 16.40 m`)!
- **Projecting Four-Column Limestone Front Loggia (`+Z`, `x = -5.6..+5.6`, `z = +5.8..+8.4`)**:
  - Four monumental Indiana-limestone columns carrying a classical entablature with blank frieze plaque (`sign_panel` 1) and triangular limestone pediment, flanked by twin terraced limestone boxwood planters, four bronze civic globe lamp posts, and a front-east freestanding illuminated civic notice kiosk (`sign_panel` 2).
- **Walkable Marble Civic Atrium (`FLOOR_Y = 0.04 m`)**:
  - Step-free open `2.20 × 2.85 m` bronze double doors on BOTH `+Z` (fountain plaza) and `-Z` (rear civic entrance) forming a bright walk-through civic hall!
  - Cream-and-charcoal checkerboard marble floor, curved Indiana-limestone & walnut City Clerk service counter, twin bronze-railed marble staircases ascending to a closed council-chamber balcony, warm hanging brass drum chandeliers, and blank framed civic-agenda boards (`sign_panel` 3).

## Signs (blank)
- `sign_panel` 1: `6.60 × 0.62 m` classical limestone-framed frieze plaque centered on the `+Z` portico entablature (`y = 9.72 m`).
- `sign_panel` 2: `1.50 × 1.00 m` bronze-framed freestanding civic notice & agenda kiosk on the front-east plaza (`x = +8.8, z = +7.8`).
- `sign_panel` 3: `1.80 × 1.10 m` framed blank council-agenda display board inside the marble civic atrium.

## Parts and checks
- **2 parts**: `damhead_city_hall` (visual mesh) + `solid-colonly` (limestone/brick walls with open walk-through `+Z`/`-Z` doors, portico columns, plaza planters, interior counter & stairs, roof & lantern tower).
- **Views to check**: front (`+Z`) rusticated limestone base, red-brick & pilastered upper council floors, 4-column limestone pediment loggia & blank frieze board, octagonal gilded-dome lantern tower & flag, plaza planters, globe lamps & notice kiosk; back (`-Z`) clean symmetrical civic rear elevation, open rear doorway, hipped slate roof, and clock lantern.
