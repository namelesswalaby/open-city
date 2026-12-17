# Visual Planning Study · `study-kit_grocery`

## Verified site & source
- **Reserve row**: `study-kit_grocery` (`staging/gemini/reserve.csv`)
- **Question**: *Find a basket route from entry through checkout*
- **Verified cell & block**: `(-79, 95)` -> `base:oxgate_flats_bottle_1` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Grocery` in `mods/base/blocks/oxgate_flats_bottle_1.tscn` — `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -20.0, 0, 20.0)` (front canopy at block `z = +35.0` directly meeting the shared `40.0 × 4.0 m` concrete `Forecourt` at `z = +37.0`, flush along its East wall `x = -3.0` against `kit_laundromat_front`)
- **Source & GLB**: `art/kit_grocery.py` (git blob `cacca3f6d0d54d84b362b5b24181a1834db03d49`) -> `mods/base/models/kit_grocery.glb` (`127,540` bytes, `2,112` tris = `1,500` seen across `23` surfaces + `612` `solid-colonly`, bbox `34.18 × 31.06 × 7.16 m`)
- **Reuse & script references**: **`2` live instances** (`mods/base/blocks/oxgate_flats_bottle_1.tscn` and `oxgate_mainsouth_b1.tscn`). Zero `.gd` script overrides (`tools/make_oxgate_flats.py` and `tools/make_oxgate_hospital.py` place them).
- **Proof & drawing**: [study-kit_grocery_current.jpg](study-kit_grocery_current.jpg) (Blender 5.3.0 EEVEE: storefront approach `h=1.25 m` + `1.65 m` eye view through West `x=-8.50` door straight across checkouts and stocked aisles), [study-kit_grocery_drawing.svg](study-kit_grocery_drawing.svg)

## Answer to the row's question
A complete shopper basket loop works cleanly with generous circulation across the `34.00 × 30.00 m` footprint: enter off `Forecourt` onto the `2.00 m` covered front walkway (`z = +15.00..+13.00`, `FLOOR_Y = 0.08 m`), pass through the open West **`2.60 × 2.50 m`** IN doorway at `x = -8.50` (`2.42 m` clear leaf-to-leaf between swung-in leaves), walk straight between Checkout 1 (`x = -11.0`) and Checkout 2 (`x = -3.80`) (`6.15 m` clear) into the `2.20 m` front cross-aisle (`z = +5.60..+7.80`), browse the East produce tables (`2.54 m` clear aisle), five stocked gondolas (`4.28 m` clear aisles), and rear refrigerated cooler cross-aisle (`2.42 m` clear), then return through any of the four checkout lanes (`x = -11.0, -3.80, +3.80, +11.0`, `6.15–6.55 m` wide) and out the matching East **`2.60 × 2.50 m`** OUT doorway (`x = +8.50`). The tightest interior clearance is **`0.94 m`** between the inward-swung door leaf tip (`z = +11.94`) and the south nose of Checkout 1/4 (`z = +11.00`) if a shopper turns immediately sharp along the glass bulkhead.

## Demonstrated problem (staged for later — do not edit live yet)
Inspecting the West entry eye-height render (`study-kit_grocery_current.jpg`, right) and `art/kit_grocery.py` (lines 112–133) exposes two concrete doorway-threshold gaps across both live instances:
1. **Raw exposed brick bulkhead ends at both doors**: The aluminum storefront mullions stop at the `y = 0.85 m` window sill (`b.box(..., 2.15, ..., 2.64)`), leaving unframed raw tan-brick bulkhead ends (`y = 0.08..0.85 m`) exposed directly beside both open `2.60 × 2.50 m` doorways.
2. **Abrupt `8 cm` walkway curb & unmarked basket/cart entry**: The concrete slab terminates vertically at `z = +15.00` (`FLOOR_Y = 0.08 m`) with no sloped cart/basket roll-in ramp off `Forecourt`, and neither entrance carries an indoor basket/cart corral or visual distinction between IN (`-8.50`) and OUT (`+8.50`).

## Matching in-game Godot check
- At `(-79, 95)` (`oxgate_flats_bottle_1`), walk off `Forecourt` (`z = +37.0`) into `Grocery` West door (`x = -8.50`), trace a full basket loop through the produce/cooler aisles and back past Checkout 3/4 out the East door (`x = +8.50`), and inspect the flush East party seam against `Laundromat` (`x = -3.0`) at noon and rain-21.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
