# Design Sheet: `stanehollow_race_pit` (1961 Old Hole Motor Club Tin Pit Shed & Starter's Box)

## Already there (Stanehollow / Old Pit)
- **Models (`art/data/stanehollow_*.json`, 18 files; `art/data/stone_*.json`, 13 files)**: includes `stanehollow_tea_hut`, `stanehollow_crusher_house`, `stanehollow_mason_shed`, `stanehollow_garage`, `stanehollow_weighbridge`, `stanehollow_depot`, `stanehollow_institute`, `stanehollow_merrock_house`, and all village stone buildings.
- **Canonical lore (`mods/base/lore/city.md:665-671`)**: *"The Old Hole (1961 to 1968; a motor club; left-over ground). The first pit was worked out by 1950. A motor club took a lease on the floor of it for almost nothing and graded a track. Built: a dirt track on the floor of a worked-out pit, **tin sheds**, a crusher at the working face beyond."*
- **Gap**: `stanehollow_tea_hut` serves spectators, but the motor club's open-bay corrugated-tin **Pit Shed & Starter's / Timekeeper's Box** does not exist yet.

## Why it exists
Bolted together in 1961 by the Old Hole Motor Club out of salvaged quarry steel and corrugated galvanized tin along the infield edge of the dirt oval: three open drive-in scrutineering/pit bays on the ground and a timber-and-glass starter's booth perched on the west roof so the flagman and timekeepers can see the whole pit floor.

## Footprint, doors, stairs & parts
- **Overall footprint**: `16.20 m` wide (X, `13.20 m` 3-bay tin shed `x = -6.40 .. +6.80 m` plus exterior west steel stair to `x = -7.80 m`) × `9.20 m` deep (Z, `z = -3.80 .. +5.40 m` including starter's balcony overhang) × `7.45 m` tall to rooftop PA horn mast.
- **Ground-level 3-Bay Corrugated-Tin Pit Shed**:
  - Three wide step-free open drive-in bays facing the dirt track (`+Z`, each `4.10 m` wide × `3.30 m` clear headroom — fits stock cars and Borg 220 easily), concrete apron slab (`y = 0.04 m`), corrugated galvanized-tin rear & end walls with subtle rust/weathering trim, and red-and-white pit-pillar crash guards.
  - Inside along the rear wall: steel tool benches, stacked spare black rubber tires, blue/red oil drums, and hanging shop lamps.
- **Elevated Starter's / Timekeeper's Tower (`x = -6.20 .. -1.60 m`, `y = 4.20 .. 6.65 m`)**:
  - Timber-clad booth with wrap-around panoramic slanted race-control glazing facing `+Z`, protruding front flagman's deck with steel railing, rooftop twin PA loudspeaker horns on a pole, and a walkable exterior open steel staircase with handrails climbing the west gable from ground (`y = 0.00 m`) up to the booth landing (`y = 4.20 m`).
- **Signs (blank)**: Blank red-framed race-club fascia banner (`sign_panel`, `5.60 × 0.72 m`) across the east pit bays + blank black-framed lap/standings board (`sign_panel`, `2.60 × 1.00 m`) across the front of the elevated starter's deck.
- **Parts & collision**: 2 parts (`stanehollow_race_pit` + `solid-colonly`), target `<= 3,500` triangles.

Next: `art/stanehollow_race_pit.py`.
