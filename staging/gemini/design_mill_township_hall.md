# Design Sheet: `mill_township_hall` (1874 Tolvermill Township Hall & Polling House)

## Already there (Tolvermill)
- **Models (`art/data/mill_*.json`, 36 files)**: includes `mill_church`, `mill_schoolroom`, `mill_union_hall`, `mill_bandstand`, `mill_store`, `mill_firehouse`, `mill_clinic`, `mill_covered_bridge`, `mill_livery_stable`, `mill_greenhouse`, `mill_pub`, `mill_boathouse`, and village homes.
- **Canonical lore (`mods/base/lore/city.md:592-615`)**: Tolvermill is an independent Indiana creek-valley village where township road levies, school questions, and water-lease meetings bring the farm families and works-shift residents together. No dedicated **Township Hall & Polling House** exists yet.

## Why it exists
Built by the township trustees in 1874 off the village green out of local red brick and creek limestone as a one-room civic meeting hall, road-board office, and polling place. Its white-timber roof belfry still calls trustees to quarterly meetings and Election Day openings.

## Footprint, doors, stairs & parts
- **Overall footprint**: `13.40 m` wide (X, `10.80 m` brick hall `x = -5.40 .. +5.40 m` plus east `1:12` stone-cheek access ramp to `+6.70 m`) × `17.20 m` deep (Z, `13.60 m` hall `z = -7.20 .. +6.40 m` + `2.20 m` pedimented limestone-columned `+Z` portico & 4 broad front stone steps to `+9.60 m`) × `11.45 m` tall to belfry spire finial.
- **Exterior architecture**: Classic 1874 Midwest red-brick Greek-Revival civic hall on a `0.68 m` dressed creek-limestone plinth, corner brick pilasters, Indiana-limestone water table & keystoned tall arched windows along both flanks, steep dark-slate front-gable roof crowned near the front by a square white-timber open **belfry cupola with hanging bronze bell** (`11.45 m`).
- **Portico, steps & ramp**: Four square white/limestone classical portico columns supporting a triangular timber pediment with a **blank carved limestone frieze tablet (`sign_panel`, `4.20 × 0.56 m`)**, 4 broad stone steps (`0.17 m` risers <= 7 in) up to `y = 0.68 m`, and a step-free `1:12` concrete-and-stone ramp along the east flank with dark iron handrails, plus a freestanding roadside civic ballot notice board (`sign_panel`) at the front-west corner.
- **Walkable interior**: Open `+Z` double front portal (`2.00 × 2.50 m`) & open `-Z` rear doorway (`1.30 × 2.25 m`, 4 rear stone steps) into a honey-pine civic meeting room (`y = 0.68 m`) with a raised oak trustee dais & speaker's podium at the north end, wooden ballot box table, 6 oak meeting benches flanking a wide central aisle, and hanging brass-globe lamps.
- **Parts & collision**: 2 parts (`mill_township_hall` + `solid-colonly`), target `<= 4,500` triangles.

Next: `art/mill_township_hall.py`.
