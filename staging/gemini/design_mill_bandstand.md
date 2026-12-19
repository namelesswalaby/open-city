# Tolvermill Village Green Bandstand (`mill_bandstand`)

## Already there
- **Existing models (`mods/base/models/mill_*` — 27 total)**: `mill_barber`, `mill_boarded_house`, `mill_cafe`, `mill_church`, `mill_clinic`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_gate`, `mill_glebe_duplex`, `mill_grain_barn`, `mill_hardware`, `mill_headgate`, `mill_laundromat`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office` (HOLD), `mill_pub`, `mill_schoolroom`, `mill_shaft`, `mill_stone_bed`, `mill_stones`, `mill_store`, `mill_union_hall`, `mill_wheel`, `mill_works_shelter`. Also `covered_bridge.glb` already exists in `mods/base/models/`.
- **Lore (`mods/base/lore/city.md:592-605`)**: Tolvermill's Green (1815–1860) is the heart of the village, surrounded by frame houses, the general store, and the church, and hosts the autumn corn festival when tents go up on the street. No village bandstand or festival gazebo exists yet.

## Why it exists
An 1892 Victorian octagonal timber-and-sandstone bandstand standing on Tolvermill Green for autumn corn-festival brass bands, Sunday afternoon concerts, and village gatherings between mill and works shifts. Reads clearly as an iconic green centerpiece from every approach and invites players up onto the stage deck.

## Size and layout
- **Overall bounds**: ~`7.6 × 8.4 × 6.7 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` front steps facing the village green / street.
- **Octagonal sandstone base (`y = 0.00..0.95 m`, `6.6 m` across flats)**:
  - Coursed warm sandstone pier skirt around the perimeter with recessed forest-green timber lattice vent panels between corner piers, topped by a projecting dressed sandstone cap rim (`y = 0.90..0.98 m`).
  - Walkable planked oak octagonal stage floor (`y = 0.95 m`, solid deck).
- **Front entry stair (`+Z`, `x = -1.15..+1.15`, `z = +3.10..+4.45`)**:
  - Wide `2.10 m` five-riser sandstone-cheeked timber stair (`y = 0.00..0.95 m`) with continuous walkable ramp collider and forest-green timber handrails on turned newel posts.
- **Open pavilion colonnade (`y = 0.95..3.65 m`)**:
  - Eight turned cream-painted timber corner columns (`0.18 × 0.18 m`) with molded bases, capitals, and carved forest-green diagonal knee brackets supporting an octagonal frieze beam (`y = 3.45..3.72 m`).
  - Continuous turned-baluster railing (`y = 0.95..1.88 m`) closing the seven non-stair sides.
  - Interior stage details: wooden bandleader's music stand centered near the front rail, two curved wooden musicians' benches along the rear rails, and warm overhead pendant globe lamps beneath the beaded timber ceiling.
- **Tiered octagonal Welsh-slate roof & cupola (`y = 3.65..6.70 m`)**:
  - Wide overhanging octagonal Welsh-slate lower roof slope (`y = 3.65..5.10 m`), crowned by an octagonal cream-and-green louvered lantern cupola (`y = 5.05..5.75 m`), steep upper slate spire cap (`y = 5.75..6.35 m`), and a brass finial & weathervane rising to `y = 6.70 m`.

## Signs (blank)
- `sign_panel` 1: `1.80 × 0.28 m` framed cream frieze plaque centered over the `+Z` front stair bay (`y = 3.58 m`).
- `sign_panel` 2: `0.78 × 0.52 m` village-green event notice board on twin green timber posts beside the front-west stair cheek.

## Parts and checks
- **2 parts**: `mill_bandstand` (visual mesh) + `solid-colonly` (octagonal base/stage floor, 8 columns, 7 perimeter railings, roof canopy, and smooth front stair ramp collider).
- **Views to check**: front (`+Z`) walkable steps, blank frieze plaque & notice board, octagonal colonnade, tiered slate pagoda roof & cupola; back (`-Z`) sandstone base piers with lattice vents, turned railings, curved stage benches, and grounded structure.
