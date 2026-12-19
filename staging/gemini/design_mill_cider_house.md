# Tolvermill Orchard Cider House (`mill_cider_house`)

## Already there
- **Existing models (`mods/base/models/mill_*` — 28 total)**: `mill_bandstand`, `mill_barber`, `mill_boarded_house`, `mill_cafe`, `mill_church`, `mill_clinic`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_gate`, `mill_glebe_duplex`, `mill_grain_barn`, `mill_hardware`, `mill_headgate`, `mill_laundromat`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office` (HOLD), `mill_pub`, `mill_schoolroom`, `mill_shaft`, `mill_stone_bed`, `mill_stones`, `mill_store`, `mill_union_hall`, `mill_wheel`, `mill_works_shelter`.
- **Lore (`mods/base/lore/city.md:585-595`)**: Tolvermill grew from the valley farms that brought their harvest to the Wend mill and hosts an autumn festival on the green when the harvest is in. No cider press house or orchard mill exists yet.

## Why it exists
An 1868 weathered-timber and sandstone-base orchard cider mill and autumn pressing shed standing along the mill lane or green edge — where local orchard apples are pressed into sweet cider, jugged at the porch tasting counter, and stacked in oak casks for Tolvermill's autumn harvest festival.

## Size and layout
- **Overall bounds**: ~`13.8 × 10.6 × 7.6 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` covered cider-porch & orchard-crate front, `-Z` orchard receiving rear.
- **Main Cider Press Hall (`x = -6.0..+2.8`, `z = -3.4..+2.4`, `8.8 × 5.8 m`)**:
  - Coursed warm sandstone lower plinth (`y = 0.04..1.05 m`) topped by warm weathered cedar vertical-board siding (`y = 1.05..3.55 m`), pitched dark-slate gable roof (ridge along X at `y = 5.85 m`) crowned by a centered louvered cedar ridge cupola & brass apple-finial spire (`y = 7.55 m`).
  - **Front Covered Timber Porch (`x = -6.0..+2.8`, `z = +2.4..+5.0`)**: flagged sandstone apron (`y = 0.04 m`), four chamfered timber porch posts with knee braces carrying a sloped Welsh-slate porch roof, sheltering slatted wooden crates heaped with red and golden apples, oak cider barrels on timber cradles, and a propped-open jug-sales counter hatch (`+Z`, `x = -0.2..+1.8`) with glass cider jugs!
  - **Walkable Pressing Room (`FLOOR_Y = 0.04 m`)**: wide open `2.00 × 2.35 m` forest-green Dutch/double plank doorway (`+Z`, `x = -4.2..-2.2`) and flush rear receiving door (`-Z`), housing a massive twin-screw heavy-oak **rack-and-cloth cider press** (`2.6 × 1.8 m`) with stacked wooden cheese-racks, iron screw rods & overhead wooden apple chute hopper, plus three iron-hooped oak fermenting vats along the east wall and a wooden jugging counter!
- **Attached East Orchard Crate Shed (`x = +2.8..+6.6`, `z = -2.8..+2.4`, `3.8 × 5.2 m`)**:
  - Open-fronted (`+Z`) heavy-timber lean-to roofed in Welsh slate, backed by a sloped-top cedar rear wall (`-Z`), stacked with tiered slatted harvest crates of red and golden orchard apples and oak cider casks on timber rails.

## Signs (blank)
- `sign_panel` 1: `3.40 × 0.42 m` forest-green-framed fascia signboard centered on the front porch roof eave (`+Z`, `y = 3.16 m`).
- `sign_panel` 2: `1.50 × 0.36 m` blank chalkboard/price panel mounted above the propped-open front cider-jug sales hatch (`+Z`, `y = 2.48 m`).

## Parts and checks
- **2 parts**: `mill_cider_house` (visual mesh) + `solid-colonly` (sandstone/timber walls with open front & rear doors, porch posts & roofs, interior cider press & vats, and east crate shed).
- **Views to check**: front (`+Z`) porch overhang with blank fascia & hatch signs, open doorway revealing twin-screw oak cider press inside, apple crates & oak barrels on porch, ridge cupola, and east open crate shed; back (`-Z`) sandstone plinth, weathered cedar boards, flush sloped east rear wall, rear receiving door, and mullioned windows.
