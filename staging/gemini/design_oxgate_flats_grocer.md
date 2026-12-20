# `oxgate_flats_grocer` — 1958 Bottom Road Flats Corner Grocery & Produce Market

**Town**: Oxgate (River Flats, Bottom Road — town service #41 beside `oxgate_laundromat`)  
**Round**: Standing List Round 23 (4/4)  
**Canonical lore**: `docs/towns/oxgate.md:55, 93` — *"The river flats, south-west: the poorest houses, on the low ground between the first railroad and Water Street"* and item 41 (*"the town's services... the flats' grocery and laundromat on Bottom Road"*).

## Already there

Checked `art/data/oxgate_*.json` (123 models), `docs/towns/oxgate.md`, and `mods/base/lore/city.md`:

- **Existing Oxgate retail / service models**: `oxgate_laundromat` (Round 21 — Bottom Road partner), `oxgate_corner_bar` (Round 22), `oxgate_coop_store` (farm feed/fencing), `oxgate_market_house` (1799 downtown market), `oxgate_mall`, `oxgate_gullys`.
- **Gap filled**: `docs/towns/oxgate.md:93` explicitly assigns *"the flats' grocery and laundromat on Bottom Road"* as Oxgate's river-flats neighborhood services; `oxgate_flats_grocer` pairs directly beside `oxgate_laundromat` to complete the Bottom Road pair.

## Why it exists

Gives Oxgate's Bottom Road river flats an approachable, authentic 1958 working-class independent neighborhood grocery with striped market awnings shading outdoor wooden produce stands, full-height storefront glass showing stocked grocery aisles, a rear alley milk-crate delivery bay, and step-free walk-through access.

## Size & siting

- **Overall footprint**: ~`15.4 × 13.4 × 5.6 m` (`x = -7.70 .. +7.70 m`, `z = -6.40 .. +7.00 m`, `y = 0.00 .. 5.60 m`).
- **Orientation**: `+Z` is the Bottom Road storefront (stepped market parapet with blank fascia signboard, red-and-cream striped awnings over sidewalk produce crates, ice chest, wide plate glass & open central double entry); `-Z` is the rear alley delivery wall with stacked crates, cooler condensers & open rear stockroom doorway.
- **Main box**: `15.20 × 10.80 m` (`x = -7.60 .. +7.60 m`, `z = -5.60 .. +5.20 m`), parapet `y = 4.65 m` stepping up to `5.55 m` at the central sign crest.

## Access, doors & interior

- **Step-free front entrance (`+Z`, `x = 0.00, z = +5.20 m`)**: Flush concrete sidewalk apron leading through an open `2.20 × 2.40 m` brushed-aluminum double doorway (swung-open glass doors pinned inward).
- **Step-free rear alley exit (`-Z`, `x = -3.80, z = -5.60 m`)**: Open `1.50 × 2.30 m` hollow-metal receiving door under a steel canopy beside wooden delivery pallets & stacked crates.
- **Walkable grocery interior**: Bright checkered tile floor, two double-sided stocked grocery gondola aisles (`>2.0 m` clear walkways), rear-wall glass-front refrigerated dairy & butcher/deli case with interior lighting, front-west checkout lane with conveyor & cash register, and overhead fluorescent shop lights.

## Signs (blank `sign_panel`)

- **Stepped parapet market fascia**: `9.40 × 0.94 m` blank `sign_panel` framed in market-red & forest-green across the `+Z` front parapet (`y = 4.05 .. 4.99 m`).
- **Interior rear deli/butcher price board**: `3.20 × 0.56 m` blank `sign_panel` mounted cleanly above the rear refrigerated dairy/deli case.

## Parts & materials

- **Two parts**: `oxgate_flats_grocer` (visible mesh) + `solid-colonly` (perimeter walls leaving `+Z`/`-Z` doorways open, sidewalk produce racks & ice chest, interior grocery gondolas, checkout counter, dairy case, rear pallets, floor slab).
- **Role palette**: `brick` (warm red-clay side & rear brick walls), `cream` (painted concrete-block storefront, parapet coping, awning stripes & shelving), `market_red` (classic grocery red awning stripes, fascia trim & accents), `market_green` (heritage market-green bulkhead, checkout counter & sign frames), `chrome` (aluminum storefront mullions, cooler trim & ice chest), `wood_crate` (slatted sidewalk produce display stands & rear alley pallets), `produce_red` / `produce_green` / `produce_orange` (vibrant outdoor fruit/veg bins & interior shelf stock), `tile_floor` / `tile_accent` (checkered vinyl grocery floor), `steel` (rooftop refrigeration condensers, rear frame & dumpster), `glass` (storefront windows & refrigerated dairy case doors), `lamp` (fluorescent ceiling strips & cooler lights), `sign_panel` (blank parapet fascia & interior butcher/deli price board).
