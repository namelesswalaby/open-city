# Design Sheet: `mill_covered_bridge` (Tolvermill Covered Bridge, 1825)

## Already there (Tolvermill)
- **Models (`art/data/mill_*.json`, 34 files)**: `mill_bandstand`, `mill_barber`, `mill_boarded_house`, `mill_boathouse`, `mill_cafe`, `mill_church`, `mill_cider_house`, `mill_clinic`, `mill_cooperage`, `mill_creamery`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_gate`, `mill_glebe_duplex`, `mill_grain_barn`, `mill_greenhouse`, `mill_hardware`, `mill_headgate`, `mill_laundromat`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office`, `mill_pub`, `mill_schoolroom`, `mill_shaft`, `mill_smithy`, `mill_stone_bed`, `mill_stones`, `mill_store`, `mill_union_hall`, `mill_wheel`, `mill_works_shelter`.
- **Canonical lore (`mods/base/lore/city.md:585-590`, `PACK.md:688`)**: *"A miller dammed the Wend at its falls and built his mill into the dam's end. The farms brought their grain, and the road was bent to cross where he had put the bridge. Built: the grist mill on its stone base at the dam's end, the miller's house, **the covered bridge**. Odd: The bridge has a roof and walls. To keep its timber trusses dry, so that they would last. They have."*
- **Gap**: Despite being named in the opening paragraph of Tolvermill's lore and defining the Indiana mill-village skyline, no covered bridge model exists yet.

## Why it exists
Built in 1825 by Tolvermill's founding miller and county road commissioners to carry grain wagons over the Wend right below the mill dam. Its weathered barn-red timber house and overhanging shingle gable roof shield the heavy oak Burr-arch and X-braced timber trusses from snow and creek spray so the span stays sound two centuries later.

## Footprint, clearance & drive-through layout
- **Overall footprint**: `8.20 m` wide (X) × `25.60 m` long (Z, including flared creek-stone wing-wall abutments at both ends) × `8.35 m` tall to ridge.
- **Timber bridge house**: `6.80 m` wide (outer walls `x = ±3.40 m`) × `22.00 m` long (`z = -11.00 .. +11.00 m`).
- **Clear drive-through portal (both `+Z` and `-Z`)**: `4.80 m` wide clear carriageway (`x = -2.40 .. +2.40 m`) × `4.10 m` clear vertical headroom (`y = 0.24 .. 4.34 m`), flanked inside by raised `0.36 m` timber wheel-guard curbs (`y = 0.42 m`) so both Borg 220 pickups (`2.73 m` mirrors, `1.90 m` tall) and pedestrians cross cleanly side by side.
- **Deck**: Heavy longitudinal timber plank roadway (`y = 0.24 m`) with slight entry approach ramps (`z = ±11.00 .. ±12.80 m`, `1:7.5` flared stone aprons down to `y = 0.00 m`) so cars and walkers roll smoothly onto the deck.
- **Exterior features**:
  - Coursed creek-limestone abutments and flared angled wing walls grounding both portals (`z = ±10.6 .. ±12.8 m`) with dressed stone cap coping.
  - Deep barn-red vertical board-and-batten timber siding (`wall`) with continuous recessed under-eave daylight vent strips (`y = 3.70 .. 4.35 m`) running along both sides so daylight rakes across the interior timber trusses.
  - Steep gabled cedar-shingle roof (`roof`) overhanging both portals by `1.10 m` with white-painted timber gable trim (`trim`), timber knee braces, and iron tie-rod washer plates.
  - Interior exposed oak diagonal X-braced Howe/Burr timber trusses (6 bays along `22 m`), overhead tie beams (`y = 4.34 m`), and warm brass-caged hanging bridge lanterns along the ridge.
- **Signs (blank)**: One blank framed cream timber portal header board (`sign_panel`, `3.80 × 0.56 m`) centered over both `+Z` and `-Z` portals for the bridge name / clearance notice (zero text on faces).

## Parts & collision
- 2 parts: `mill_covered_bridge` (visible mesh) and `solid-colonly` (clean drive-through deck, approach ramps, stone wing-wall abutments, side truss walls, and roof header keeping the full `4.80 × 4.10 m` tunnel unobstructed).
- Target budget: `<= 5,000` triangles.

Next: `art/mill_covered_bridge.py`.
