# `oxgate_laundromat` — 1964 Bottom Road Flats Coin Laundromat

**Town**: Oxgate (River Flats, Bottom Road — town service #41)  
**Round**: Standing List Round 21 (4/4)  
**Canonical lore**: `docs/towns/oxgate.md:55, 93` — *"The river flats, south-west: the poorest houses, on the low ground between the first railroad and Water Street"* and item 41 (*"the town's services... the flats' grocery and laundromat on Bottom Road"*).

## Already there

Checked `art/data/oxgate_*.json` (121 models), `docs/towns/oxgate.md`, and `mods/base/lore/city.md`:

- **Existing Oxgate service & strip models**: `oxgate_bowling_alley`, `oxgate_clinic`, `oxgate_coop_store`, `oxgate_funeral_home`, `oxgate_gullys`, `oxgate_ice_house`, `oxgate_lumber_yard`, `oxgate_motors`, `oxgate_phone_exchange`, `oxgate_post_office`, `oxgate_roller_rink`, `oxgate_self_storage`, `oxgate_substation`, `oxgate_truck_stop`, `oxgate_veterinary`.
- **Gap filled**: `docs/towns/oxgate.md:93` explicitly assigns a neighborhood laundromat on Bottom Road serving the river flats, and Oxgate currently has no laundromat model (only `mill_laundromat` exists for Tolvermill).

## Why it exists

Gives Oxgate's Bottom Road river flats its named neighborhood utility landmark: an approachable, warmly lit 1964 brick-and-turquoise coin laundromat whose full-height plate-glass windows reveal stainless washers, porthole dryers, folding tables, and waiting benches inside, backed by a distinct bank of galvanized dryer exhaust stacks on the alley elevation.

## Size & siting

- **Overall footprint**: ~`15.8 × 11.8 × 5.75 m` (`x = -7.40 .. +8.45 m` including projecting east corner blade sign, `z = -5.65 .. +6.15 m`, `y = 0.00 .. 5.75 m`).
- **Orientation**: `+Z` is the Bottom Road storefront (full-height plate-glass display windows, cantilevered lit aluminum awning, blank fascia & corner blade signs, open step-free front entry); `-Z` is the rear alley elevation with 5 galvanized gooseneck dryer exhaust vent stacks, utility closet, and open rear exit.
- **Main box**: `14.40 × 10.20 × 4.45 m` painted tan-red brick & block single-storey shell topped by a turquoise enameled metal fascia parapet (`y = 3.25 .. 4.45 m`).

## Access, doors & interior

- **Step-free front entrance (`+Z`, `x = 0.00, z = +4.80 m`)**: Flush concrete sidewalk apron under a `1.35 m` lit aluminum canopy opening into an unobstructed `1.80 × 2.34 m` aluminum-framed double doorway (swung-open glass door).
- **Step-free rear alley exit (`-Z`, `x = -4.20, z = -5.40 m`)**: Open `1.40 × 2.24 m` hollow-metal service door under a compact metal rain hood.
- **Walkable bright tiled interior**:
  - West wall bank of 6 tall cream-enameled stacked commercial dryers with dark-glass porthole doors and chrome bezels.
  - Central back-to-back island of 8 stainless-steel front-loading commercial washers (`4` per side) flanked by `2.2 m+` walkable aisles.
  - East wall Formica folding counter with bright yellow/coral laundry baskets, wall-mounted coin changer & soap vending machine, retro orange waiting bench inside the `+Z` glass window, wheeled chrome laundry cart, and overhead fluorescent light troffers.

## Signs (blank `sign_panel`)

- **Storefront fascia sign cabinet**: `9.20 × 0.84 m` blank `sign_panel` centered across the turquoise `+Z` parapet (`y = 3.45 .. 4.29 m`).
- **Projecting east corner blade sign**: `0.92 × 1.56 m` double-sided blank `sign_panel` on dark-steel wall brackets (`x = +7.35 .. +8.45 m`, visible along Bottom Road).
- **Interior price / wash-cycle board**: `1.60 × 0.80 m` blank `sign_panel` mounted above the east soap vending machine.

## Parts & materials

- **Two parts**: `oxgate_laundromat` (visible mesh) + `solid-colonly` (perimeter walls leaving `+Z`/`-Z` doorways open, dryer bank, central washer island, folding counter, floor slab).
- **Role palette**: `brick` (warm working-class tan-red brick flanks & rear), `turquoise` (mid-century aqua-turquoise glazed storefront bulkhead & parapet fascia), `mustard` (retro golden-yellow trim strip & laundry basket), `coral` (retro orange-coral waiting bench & basket), `chrome` (anodized aluminum storefront mullions, washer fronts, porthole rings & cart), `cream` (enameled dryer cabinets, parapet molding & Formica counter), `tile_floor` (bright speckled cream linoleum floor), `tile_accent` (aqua floor aisle stripes), `steel` (rooftop makeup-air unit, rear service frame, blade brackets & galvanized dryer exhaust stacks), `dark_porthole` (deep washer/dryer drum windows), `glass` (full-height storefront plate glass), `lamp` (awning soffit light strips & ceiling fluorescent troffers), `sign_panel` (blank fascia, corner blade & interior wash-rules signs).
