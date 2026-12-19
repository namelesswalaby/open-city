# Tolvermill Village Smithy & Wheelwright (`mill_smithy`)

## Already there
- **Existing models (`mods/base/models/mill_*` — 30 total)**: `mill_bandstand`, `mill_barber`, `mill_boarded_house`, `mill_cafe`, `mill_church`, `mill_cider_house`, `mill_clinic`, `mill_creamery`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_gate`, `mill_glebe_duplex`, `mill_grain_barn`, `mill_hardware`, `mill_headgate`, `mill_laundromat`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office` (HOLD), `mill_pub`, `mill_schoolroom`, `mill_shaft`, `mill_stone_bed`, `mill_stones`, `mill_store`, `mill_union_hall`, `mill_wheel`, `mill_works_shelter`.
- **Lore (`mods/base/lore/city.md:585-595`)**: Tolvermill grew from the valley farms that hauled grain across the covered bridge to the Wend mill. No village smithy or farrier/wheelwright shop exists yet.

## Why it exists
An 1838 creek-valley village blacksmith and wheelwright shop standing by Tolvermill's lane — where farm horses are shod beneath an open front timber shoeing porch and oak grain-wagon wheels are tyred beside a glowing brick-chimney forge hearth.

## Size and layout
- **Overall bounds**: ~`12.8 × 9.6 × 7.4 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` open timber shoeing-bay porch front, `-Z` mill-lane rear.
- **Sandstone-Plinth & Barn-Red Timber Smithy Hall (`x = -5.4..+3.0`, `z = -3.2..+2.2`, `8.4 × 5.4 m`)**:
  - Coursed warm sandstone lower walls (`y = 0.04..1.25 m`) topped by weathered barn-red vertical board siding (`y = 1.25..3.55 m`) with cream corner trim, split dark-slate gable roof (ridge along X at `y = 5.65 m`), and a stepped sandstone-and-red-brick forge hearth chimney rising through the west roof slope to `y = 7.40 m`.
  - **Open Front Timber Farrier & Shoeing Porch (`+Z`, `x = -5.4..+3.0`, `z = +2.2..+4.7`)**: flagged sandstone apron (`y = 0.04 m`), four chamfered timber posts on stone plinths with knee braces carrying a sloped Welsh-slate porch roof & blank fascia `sign_panel`, sheltering a heavy oak hitching rail, wooden farrier's shoeing box, water-filled timber horse trough, and spoked wooden farm-wagon wheels leaning against the sandstone plinth!
  - **Walkable Forge & Wheelwright Interior (`FLOOR_Y = 0.04 m`)**: wide open `2.60 × 2.55 m` double cross-braced barn-red plank doorway (`+Z`, `x = -3.4..-0.8`) and flush rear lane door (`-Z`), housing a brick blacksmith hearth with glowing red-orange coal fire & tapered black-iron hood, cast-iron horn anvil on an oak block, timber slack tub, and an oak wheelwright's hub-and-spoke workbench!
- **Attached East Timber Wagon-Timber & Iron Rack Lean-To (`x = +3.0..+6.0`, `z = -2.6..+2.2`, `3.0 × 4.8 m`)**:
  - Open-fronted (`+Z`) timber-and-slate lean-to with flush sloped barn-red rear wall (`-Z`), storing stacked oak wheel-felloe timbers, iron wheel rims, and a wooden farm-wagon axle assembly on sawhorses.

## Signs (blank)
- `sign_panel` 1: `3.20 × 0.42 m` iron-framed fascia signboard centered proudly on the outer `+Z` shoeing-porch roof eave (`y = 3.16 m`).
- `sign_panel` 2: `0.95 × 0.60 m` hanging wrought-iron trade sign suspended from a scrolled iron bracket on the front-east porch post (`x = +2.85, z = +5.15`).

## Parts and checks
- **2 parts**: `mill_smithy` (visual mesh) + `solid-colonly` (sandstone/timber walls with open front & rear doors, porch posts & roofs, interior forge/anvil/bench, hitching rail, trough, and east timber lean-to).
- **Views to check**: front (`+Z`) barn-red & sandstone shop with brick hearth chimney, covered farrier shoeing porch, hitching rail, spoked wagon wheels, open double doorway revealing glowing coal forge & anvil inside, east timber rack lean-to, and both blank `sign_panel`s; back (`-Z`) sandstone plinth, barn-red siding, mullioned windows, flush sloped east lean-to wall, rear door, and brick chimney.
