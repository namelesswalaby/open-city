# Visual Planning Study · `study-kit_tire_centre`

## Verified site & source
- **Reserve row**: `study-kit_tire_centre` (`staging/gemini/reserve.csv`)
- **Question**: *Trace the middle bay through to the rear exit*
- **Verified cell & block**: `(-65, 79)` -> `base:oxgate_strip_4w` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Anchor` in `mods/base/blocks/oxgate_strip_4w.tscn` — `Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, -28.0, 0, -23.0)` (model `+Z` front faces East toward Elm Street at `x = -18.0`; model `-Z` rear exit lands at `x = -38.0`, only **`1.00 m`** inside the west edge of the `78 × 78 m` asphalt pad at `x = -39.0`)
- **Source & GLB**: `art/kit_tire_centre.py` (git blob `9933556f2175f6207a8ce05f05d3e1a180286b56`) -> `mods/base/models/kit_tire_centre.glb` (`166,200` bytes, `2,832` tris = `1,920` seen across `19` surfaces + `912` `solid-colonly`, bbox `26.06 × 20.17 × 6.79 m`)
- **Reuse & script references**: **`3` live instances** across `mods/base/blocks/oxgate_strip_4w.tscn`, `oxgate_strip_7e.tscn`, and `oxgate_mainsouth_a1.tscn`. Zero `.gd` script overrides (`tools/make_oxgate_crossroads.py` and `tools/make_oxgate_hospital.py` place it).
- **Proof & drawing**: [study-kit_tire_centre_current.jpg](study-kit_tire_centre_current.jpg) (Blender 5.3.0 EEVEE: customer pavilion + 3 bays at `h=1.25 m`, plus straight-through Bay 2 view with a centred Borg 220), [study-kit_tire_centre_drawing.svg](study-kit_tire_centre_drawing.svg)

## Answer to the row's question
Middle Bay 2 (`x = +4.10`, between Bay 1 at `-1.70` and Bay 3 at `+9.90`) is an unobstructed `19.44 m` straight-through bore (`z = +10.00` to `z = -10.00`, `FLOOR_Y = 0.06 m`) with identical **`4.20 × 3.60 m`** open front and rear roll-up doorways and no rear tire rack blocking the exit (tire racks sit only behind Bays 1 and 3). A centred **Borg 220** (`1.98 × 5.90 m` collision, `2.73 m` mirrors, `1.90 m` tall) clears both doorways by **`0.735 m`/side** horizontally and **`1.70 m`** overhead, and clears the `3.75 m` overhead lift crossbeam at `z = +1.80` by **`1.85 m`**. However, the Borg 220's `±2.25 m` player exit probe clears the solid inner faces of the 2-post hydraulic lift (`±2.27 m`, `4.54 m` inner face-to-face) by only **`0.02 m` (`2 cm`)**, and at `oxgate_strip_4w` the rear exit opens `1.00 m` from the west edge of the `78 × 78 m` asphalt pad (`x = -39.0`), so a truck driving straight out the rear crosses off the block pad immediately.

## Demonstrated problem (staged for later — do not edit live yet)
Two related drive-through usability gaps show clearly in the current view and measured section across all `3` live instances:
1. **Unmarked bare bay openings**: All three front bays and the rear exit cut straight into pale stucco piers with no steel jamb guards, no corner crash bollards, and no painted floor wheel-guide stripes distinguishing the drive-through Bay 2 lane from dead-end Bays 1 and 3.
2. **Razor-thin `2 cm` lift exit-probe margin**: With `half_span = 2.40 m` (`0.26 m` posts), the solid lift columns (`±2.27 m`) leave only `2 cm` for the Borg 220's `±2.25 m` exit probe; widening `half_span` to `2.50 m` (`4.74 m` clear) fits inside the `5.80 m` bay pitch and gives `12 cm` exit-probe spare with zero extra triangles or surfaces.

## Matching in-game Godot check
- At `(-65, 79)` (`oxgate_strip_4w`), drive a Borg 220 east-to-west straight through `Anchor` Bay 2 (`x = +4.10`), stop centred between the lift posts (`z = +1.80`) to test driver dismount (`±2.25 m` probes), then continue out the `-Z` rear exit to confirm ground/curb clearance beyond `x = -39.0` into the neighbouring cell.
- Verify noon and rain-21 visibility of the open rear daylight bore from the Elm Street lot approach (`1.25 m` driver height).

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21), frame GPU ms, or live Borg 220 physics drive-through / dismount probe test (no `.godot/` import cache in this staging worktree; live files remain untouched).
