# Design Sheet: `mill_livery_stable` (1848 Tolvermill Livery & Wagon Barn)

## Already there (Tolvermill)
- **Models (`art/data/mill_*.json`, 35 files)**: includes `mill_covered_bridge`, `mill_grain_barn`, `mill_smithy`, `mill_cooperage`, `mill_cider_house`, `mill_creamery`, `mill_garage`, `mill_hardware`, `mill_greenhouse`, `mill_church`, `mill_schoolroom`, `mill_store`, `mill_pub`, `mill_clinic`, `mill_firehouse`, `mill_boathouse`, and village homes.
- **Canonical lore (`mods/base/lore/city.md:585-598`)**: Farm grain wagons gathered round Tolvermill's green beside the bridge and church, and each autumn *"when the corn is in, the festival's tents go up on the street."* No village livery/wagon barn exists yet.

## Why it exists
Built in 1848 across from the church green to shelter visiting farm teams and grain wagons waiting their turn at the mill stones. Today the whitewashed monitor barn houses Tolvermill's heritage wagons, harvest-festival tent frames, and a couple of neighbourhood tractors.

## Footprint, doors, layout & parts
- **Overall footprint**: `14.80 m` wide (X, `x = -7.40 .. +7.40 m`) × `11.60 m` deep (Z, `z = -5.80 .. +5.80 m` including overhanging hay-fork hood and open door clearance) × `8.85 m` tall to central monitor cupola ridge.
- **Structure**: Weathered whitewashed-cream vertical board-and-batten timber monitor barn resting on a `0.45 m` coursed creek-limestone plinth, with dark-shingle gable side roofs stepping up to a raised central glazed clerestory monitor aisle (`y = 6.20 .. 8.85 m`) and projecting front timber hay-hoist gable hood (`z = +5.20 .. +6.40 m`) with iron pulley beam.
- **Drive-through portals (`+Z` and `-Z`)**: Step-free `3.80 m` wide × `3.40 m` tall open central wagon aisle (`x = -1.90 .. +1.90 m`, clear for Borg 220 & heritage wagons) flanked on both facades by swung-open X-braced forest-green timber barn doors.
- **Walkable interior**: Timber plank center aisle (`y = 0.04 m`), four oak horse/wagon stall bays (two west, two east) with low timber partitions & hay mangers, east tack-room workbench, exposed timber monitor posts, and hanging warm barn lanterns.
- **Signs (blank)**: Blank forest-green framed timber gable signboard (`sign_panel`, `4.20 × 0.62 m`) centered above the `+Z` wagon doorway beneath the projecting hay hood.
- **Parts & collision**: 2 parts (`mill_livery_stable` + `solid-colonly`), target `<= 4,000` triangles.

Next: `art/mill_livery_stable.py`.
