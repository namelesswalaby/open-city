# Visual Planning Study · `study-kit_family_restaurant`

## Verified site & source
- **Reserve row**: `study-kit_family_restaurant` (`staging/gemini/reserve.csv`)
- **Question**: *Trace the door to the host stand and first table*
- **Verified cell & block**: `(-62, 79)` -> `base:oxgate_mainnorth_b1` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Restaurant` in `mods/base/blocks/oxgate_mainnorth_b1.tscn` — `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -43.0, 0, 11.0)` (front porch edge at block `z = +21.0`, opening directly onto `DragparkLot1` just `2.70 m` north of parking `Row1` at `z = +23.7`)
- **Source & GLB**: `art/kit_family_restaurant.py` (git blob `395bc7de0fba7f702938aad35377da1c74157461`) -> `mods/base/models/kit_family_restaurant.glb` (`185,788` bytes, `3,168` tris = `1,872` seen across `19` surfaces + `1,296` `solid-colonly`, bbox `14.84 × 20.78 × 6.73 m`)
- **Reuse & script references**: **`2` live instances** (`mods/base/blocks/oxgate_mainnorth_b1.tscn` and `oxgate_mainsouth_c1.tscn`). Zero `.gd` script overrides (`tools/make_oxgate_hospital.py` places both).
- **Proof & drawing**: [study-kit_family_restaurant_current.jpg](study-kit_family_restaurant_current.jpg) (Blender 5.3.0 EEVEE: front porch/gable approach `h=1.25 m` + `1.65 m` eye view through open doorway to host stand and flanking tables), [study-kit_family_restaurant_drawing.svg](study-kit_family_restaurant_drawing.svg)

## Answer to the row's question
From the Main Street North parking apron (`z = +10.00`), guests step up **`0.08 m`** (`FLOOR_Y = 0.08 m`) onto the `1.80 m` covered timber porch between the inner porch posts (`4.46 m` clear) and pass through the open **`1.80 × 2.35 m`** double doorway (`1.64 m` clear leaf-to-leaf between swung-in leaves at `x = ±0.85`). Straight inside, the timber **host stand** sits offset to the right at `(x = +2.10, z = +6.35)` (`1.88 m` diagonal reach from the threshold, keeping the `2.60 m` central carpet runner unobstructed). From the host stand's east edge (`x = +2.65`), the first East window table at `(+4.75, +4.50)` is `2.30 m` away with a **`1.425 m`** clear passage between the host stand and table edge, while the opposing East and West table rows (`x = ±4.75`) leave **`8.15 m`** center-to-center (`6.80 m` clear table-edge-to-table-edge) down the main dining hall.

## Demonstrated problem (staged for later — do not edit live yet)
Inspecting `art/kit_family_restaurant.py` (`_dining_table()`, lines 59–66) and the eye-height window view reveals two immediate visual defects across both live instances:
1. **All 16 dining chairs float `39 cm` above the floor with zero legs**: Each chair builds only a seat slab (`y = FLOOR_Y + 0.39..0.49`) and backrest (`y = FLOOR_Y + 0.44..1.00`), clearly visible floating through both front dining windows.
2. **Unframed brick front doorway & unbeveled `8 cm` porch lip**: The open `1.80 × 2.35 m` front doorway cuts straight into bare brick with no white `trim` jamb/header casing matching the adjacent dining windows, and the `8 cm` concrete porch slab stops vertically at `z = +10.00` without a beveled entry apron.

## Matching in-game Godot check
- At `(-62, 79)` (`oxgate_mainnorth_b1`), stand on `DragparkLot1` north of `Row1` (`z = +23.7`) at noon and rain-21, walk up onto the porch (`z = +21.0`), through the `1.64 m` doorway, past the host stand (`+2.10, +6.35`), and around the first East table (`+4.75, +4.50`) to confirm navigation clearance and chair visibility through the windows.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
