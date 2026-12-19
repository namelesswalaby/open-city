# Design Sheet: `oxgate_ice_house` (1904 Oxgate Railroad Ice House & Cold-Storage Plant)

## Already there (Oxgate)
- **Models (`art/data/oxgate_*.json`, 119 files)**: includes `oxgate_freight_house`, `oxgate_union_station`, `oxgate_engine_house`, `oxgate_signal_tower`, `oxgate_brewery`, `oxgate_grain_elevator`, `oxgate_market_house`, `oxgate_sale_ring`, `oxgate_veterinary`, `oxgate_canal_drydock`, `oxgate_river_warehouse`, and all town civic/commercial/industrial buildings.
- **Canonical lore (`mods/base/lore/city.md:675-689`, `docs/towns/oxgate.md`)**: Oxgate is a Midwest railroad, cattle-market, canal, and brewery town. While rail freight (`oxgate_freight_house`) and grain storage (`oxgate_grain_elevator`) exist, Oxgate has no **Railroad Ice House & Cold-Storage Plant** to ice refrigerated beef cars and store lake/manufactured block ice.

## Why it exists
Built beside the Oxgate rail siding and canal basin in 1904 with thick windowless double-brick walls and sawdust-insulated timber vaults to store winter lake ice (and later ammonia-chilled ice blocks) for Oxgate's cattle market, brewery, and refrigerator freight cars.

## Footprint, doors, docks & parts
- **Overall footprint**: `19.40 m` wide (X, `16.40 m` brick hall `x = -8.20 .. +8.20 m` plus east dock ramp & west dock stairs) × `13.40 m` deep (Z, `10.00 m` hall `z = -5.00 .. +5.00 m` + `2.60 m` elevated `+Z` timber icing dock `z = +5.00 .. +7.60 m`) × `12.60 m` tall to louvered rooftop ventilator penthouse (`11.55 m` slate gable ridge).
- **Exterior architecture**: Monumental windowless Midwest red-brick masonry cold hall articulated by stepped full-height brick buttress pilasters, recessed blind brick bays, Indiana-limestone plinth & cornice trim, dark-slate gable roof crowned with a continuous louvered timber ventilator cupola (`12.60 m`), and a side steel ammonia-condenser cooling bank on the `-Z` rear wall.
- **Elevated `+Z` Reefer Icing Dock (`y = 1.08 m`)**: Heavy timber-plank loading dock on concrete piers running the full `16.40 m` front under a bracketed corrugated-tin rain canopy (`y = 4.20 m`), reached by 6 wide timber stairs on the west end (`0.18 m` risers -> `7` risers × `0.154 m`! Let's use `7` risers of `0.154 m <= 7 in`!) and a sloped walk-up timber ramp along the east flank.
- **Walk-in Cold Vault Portal & Interior**: Wide open `2.40 × 2.50 m` insulated doorway centered on the `+Z` dock (`y = 1.08 .. 3.58 m`) with its thick `0.24 m` steel-banded beveled oak freezer door swung wide open beside the jamb; walkable timber-duckboard interior floor (`y = 1.08 m`) lined on both sides with stacked pale-blue translucent harvested ice blocks (`ice` role), overhead steel ice-trolley rails, and frosted caged cold-room lamps.
- **Signs (blank)**: Prominent Indiana-limestone framed blank brick frieze signboard (`sign_panel`, `7.60 × 0.96 m`) high on the `+Z` facade above the loading dock canopy.
- **Parts & collision**: 2 parts (`oxgate_ice_house` + `solid-colonly`), target `<= 4,000` triangles.

Next: `art/oxgate_ice_house.py`.
