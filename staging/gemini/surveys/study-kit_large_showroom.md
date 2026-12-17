# Visual Planning Study · `study-kit_large_showroom`

## Verified site & source
- **Reserve row**: `study-kit_large_showroom` (`staging/gemini/reserve.csv`)
- **Question**: *Distinguish public entry and vehicle display from the approach*
- **Verified cell & block**: `(-60, 79)` -> `base:oxgate_dealer_a1` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Showroom` in `mods/base/blocks/oxgate_dealer_a1.tscn` — `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0, 2.5)` (south showroom glass facade at block `z = +20.0`, facing south across `DragparkLot2` and the front vehicle display bays along `z = +32.9` toward Main Street)
- **Source & GLB**: `art/kit_large_showroom.py` (git blob `53a09002a3fc80f8cb887e269c9deedc91c9fb03`) -> `mods/base/models/kit_large_showroom.glb` (`220,576` bytes, `3,852` tris = `2,304` seen across `19` surfaces + `1,548` `solid-colonly`, bbox `60.07 × 35.22 × 7.39 m`)
- **Reuse & script references**: **`1` live instance** (`mods/base/blocks/oxgate_dealer_a1.tscn`). Zero `.gd` script overrides (`tools/make_oxgate_hospital.py` places it).
- **Proof & drawing**: [study-kit_large_showroom_current.jpg](study-kit_large_showroom_current.jpg) (Blender 5.3.0 EEVEE: Main Street `58 m` approach `h=1.25 m` + `1.65 m` eye view comparing the `-22.50` vehicle portal against the `-11.00` public entry), [study-kit_large_showroom_drawing.svg](study-kit_large_showroom_drawing.svg)

## Answer to the row's question
From the Main Street approach (`58 m` south at `h=1.25 m`), the `60.00 × 35.00 m` dealership cleanly separates the **tall `6.80 m` silver-aluminum glazed Showroom Wing (`x = -30.0..+8.40`)** from the **stepped-down `5.80 m` pale-precast Service Wing (`x = +8.40..+30.00`)**, each with its own cobalt stripe and blank `sign_panel` (`18.00 × 1.25 m` vs `11.00 × 0.85 m`). Inside the showroom frontage (`z = +17.50`, low `FLOOR_Y = 0.04 m` roll-in slab), the **public pedestrian double entrance** at `x = -11.00` (`2.80 × 2.65 m`, `2.62 m` clear leaf-to-leaf, opening straight onto the `8.20 × 8.20 m` display pad and greeting podium) is marked by a bold `4.20 × 4.55 m` charcoal steel portal frame, flanked by `4.15 m` tall mullioned display windows (`y = 0.25..4.40 m`, `6.80 m` and `8.80 m` spans). Further west at `x = -22.50`, an open `4.40 × 3.50 m` **showroom vehicle entrance** opens directly onto the `37 × 20 m` terrazzo display floor (clearing a Borg 220's `2.73 m` mirrors by `0.835 m`/side and `1.90 m` roof by `1.60 m`).

## Demonstrated problem (staged for later — do not edit live yet)
In the eye-height approach comparison (`study-kit_large_showroom_current.jpg`, right), two legibility flaws blur the boundary between display windows, vehicle portal, and public entrance:
1. **Unframed showroom vehicle portal (`x = -22.50`)**: Unlike the three service-wing bays (`+14.50, +21.00, +26.40`), the `4.40 × 3.50 m` showroom vehicle opening has **no steel lintel header, no vertical jamb surround, no stowed roll-up door housing, and no corner bollards**, making it read from the lot like a missing pane of display glass rather than a deliberate drive-in vehicle door.
2. **Flat `0.22 m` public entry trim with no weather canopy**: The `x = -11.00` pedestrian charcoal frame projects only `0.22 m` proud of the `38.4 m` facade with zero rain canopy/eyebrow or walk-off mat, giving minimal shadow contrast from Main Street (`40+ m`) compared to `kit_showroom`'s arched eyebrow.

## Matching in-game Godot check
- At `(-60, 79)` (`oxgate_dealer_a1`), approach `Showroom` from Main Street (`z = +41.0`) past the parked lot display rows (`z = +32.9`) at `1.25 m` driver height at noon and rain-21 to verify whether the `-11.00` public entry reads unmistakably ahead of the `-22.50` vehicle gap and `+14.50` service drive.
- Drive a Borg 220 straight through the `+14.50` `4.50 × 3.60 m` service drive-through lane and also into the `-22.50` showroom vehicle opening to verify zero collider snag on the `4 cm` roll-in slab.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21), frame GPU ms, or interactive player / Borg 220 drive-through check (no `.godot/` import cache in this staging worktree; live files remain untouched).
