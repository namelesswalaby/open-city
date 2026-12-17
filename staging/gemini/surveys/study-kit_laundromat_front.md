# Visual Planning Study · `study-kit_laundromat_front`

## Verified site & source
- **Reserve row**: `study-kit_laundromat_front` (`staging/gemini/reserve.csv`)
- **Question**: *Draw the window section and mark what a passerby can actually see*
- **Verified cell & block**: `(-79, 95)` -> `base:oxgate_flats_bottle_1` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Laundromat` in `mods/base/blocks/oxgate_flats_bottle_1.tscn` — `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0, 27.9)` (exact `6.00 × 14.20 m` end bay sitting dead-flush along its West party wall `x = -3.0` against `Grocery`'s East wall and dead-flush along its front canopy `z = +35.0` against the shared `40.0 × 4.0 m` concrete `Forecourt`, with `CarPark` immediately east)
- **Source & GLB**: `art/kit_laundromat_front.py` (git blob `e6a68561e65cb8dbf0ded2c98f6c20ebd1628a74`) -> `mods/base/models/kit_laundromat_front.glb` (`132,388` bytes, `2,220` tris = `1,632` seen across `17` surfaces + `588` `solid-colonly`, bbox `6.00 × 14.28 × 5.97 m`)
- **Reuse & script references**: **`1` live instance** (`mods/base/blocks/oxgate_flats_bottle_1.tscn`). Zero `.gd` script overrides (`tools/make_oxgate_flats.py` places it).
- **Proof & drawing**: [study-kit_laundromat_front_current.jpg](study-kit_laundromat_front_current.jpg) (Blender 5.3.0 EEVEE: `14 m` sidewalk approach `h=1.25 m` + passerby eye `h=1.65 m` at `z = +7.6` looking straight through the front glass), [study-kit_laundromat_front_drawing.svg](study-kit_laundromat_front_drawing.svg)

## Answer to the row's question
From a `1.75 m` passerby (`1.65 m` eye) walking on `Forecourt` (`z = +7.50`, `2.40 m` outside the glass at `FRONT_Z = +5.10`), the **`3.30 × 2.50 m`** plate-glass storefront (`y = 0.56..3.06 m` over a low `0.48 m` brick bulkhead above `FLOOR_Y = 0.08 m`) gives an unusually clear, deep interior read:
- **Lower sightline over the `0.56 m` sill** reaches the interior tile floor (`y = 0.08 m`) at `z = +4.04 m` (`1.06 m` inside the glass), placing **100% of all 7 stainless front-load washers** along the East wall (`z = +3.45..-4.05`, concrete plinth at `y = 0.28 m`, dark drum portholes at `y = 0.76 m`, teal control bezels at `y = 1.20 m`) cleanly inside view.
- **Mid and upper sightlines** (reaching the `3.85 m` ceiling at `z = +3.76 m`, well clear of the `3.27 m` front canopy soffit) show the entire `3.88 m` clear central aisle, **all 5 stacked West dryers** (`y = 0.08..2.16 m`), the front-West folding counter, 3 of the 4 ceiling fluorescent troffers, and the rear-wall soap vending and coin-changer machines (`z = -6.50`).

## Verdict: **KEEP** (one thing worth keeping as-is)
This is one of the strongest small-footprint storefronts in the Oxgate kit and does **not** need a live rework:
- Unlike several larger strip buildings, `kit_laundromat_front` already has **full-height aluminum door jambs** (`x = -2.38, -0.92`), clean mullions stopping squarely on the brick sill, a wide `1.34 m` clear doorway (leaf folded flat against the West pier), grounded machines on a raised washer plinth, zero floating furniture, zero side overhangs beyond `x = ±3.00 m`, and an unmistakable street-level identity from both `14 m` away and sidewalk eye height.

## Matching in-game Godot check
- At `(-79, 95)` (`oxgate_flats_bottle_1`), walk past `Laundromat` along `Forecourt` (`z = +37.0`) at noon and rain-21 at `1.65 m` eye height to confirm glass translucency/reflections let the 7 East washers and teal bezels read clearly, and inspect the flush West seam against `Grocery` (`x = -3.0`) for zero z-fighting.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
