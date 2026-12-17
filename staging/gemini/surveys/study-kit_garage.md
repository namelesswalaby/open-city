# Visual Planning Study · `study-kit_garage`

## Verified site & source
- **Reserve row**: `study-kit_garage` (`staging/gemini/reserve.csv`)
- **Question**: *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance*
- **Verified cell & block**: `(-80, 93)` -> `base:oxgate_flats_ash_0` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/GarageN1` in `mods/base/blocks/oxgate_flats_ash_0.tscn` — `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -32.52, 0, -7.75)` (front drive-in doorway faces South `+Z` at block `z = -4.55`, bridged by a `3.2 × 1.6 m` concrete apron onto the `6.20 m` gravel `Alley` spanning `z = -3.10..+3.10`)
- **Source & GLB**: `art/kit_garage.py` (git blob `d0e51c550bce2ab3949615e4ccaeeffeef7b8061`) -> `mods/base/models/kit_garage.glb` (`103,484` bytes, `1,740` tris = `1,476` seen across `12` surfaces + `264` `solid-colonly`, bbox `4.92 × 7.33 × 4.795 m`)
- **Reuse & script references**: **`97` live instances** across all `21` Oxgate Flats alley blocks (`oxgate_flats_*`). Zero `.gd` script overrides (`tools/make_oxgate_flats.py` places and game-paints `siding`/`siding_line`/`roof`/`trim`/`door`; Oxgate Edge already uses the wider `kit_garage_clear`).
- **Proof & drawing**: [study-kit_garage_current.jpg](study-kit_garage_current.jpg) (Blender 5.3.0 EEVEE: alley approach `h=1.25 m` + close-up `h=1.45 m` of the `2.72 × 2.25 m` bay opening with a centred Borg 220), [study-kit_garage_drawing.svg](study-kit_garage_drawing.svg)

## Answer to the row's question
`kit_garage` is a period 1920s compact single-car alley garage (`4.20 × 6.40 m` shell, `3.80 × 6.00 m` clear interior, **`5.27 m`** clear floor ahead of the `0.66 m` rear timber workbench, **`2.72 × 2.25 m`** open front doorway over a `0.55 m` sloped concrete apron `0.01 -> 0.08 m`, and an unobstructed `1.00 × 2.10 m` west side personnel door `1.55 m` back from the apron whose leaf folds flat against the inside west wall).
- **Tightest vehicle clearance against a Borg 220** (`1.98 × 5.90 m` collision, `2.73 m` mirrors, `6.27 m` visible, `1.90 m` tall, `±2.25 m` exit probes):
  - **Door mirrors**: **`-0.01 m` (`-0.5 cm`/side clash)** (`2.73 m` mirrors vs `2.72 m` door opening; visually confirmed in `study-kit_garage_current.jpg`, right).
  - **Interior depth**: **`-1.00 m` overhang** (`6.27 m` truck vs `5.27 m` ahead of rear workbench; tailgate protrudes past the apron into the alley).
  - **Driver exit probes**: **`-0.35 m`/side wall clash** (`±2.25 m` probes vs `±1.90 m` inside walls).
  - **Alley sweep (`oxgate_flats_ash_0`)**: The `6.20 m` wide gravel alley (`z = -3.10..+3.10`) also sits tighter than a full-size truck's 90° turn-in radius, while compact cars (`<= 1.85 × 4.60 m`) clear the `2.72 m` bay (`0.43 m`/side) and `5.27 m` depth (`0.67 m` spare) comfortably.
- **Nearest pedestrian crossing**: The gravel alley (`6.20 m` wide) serves as shared foot/car passage directly across `ApronN1`, `1.55 m` south of the west walk-in door.

## Demonstrated problem (staged decision — do not resize `kit_garage` live!)
As documented when `kit_garage_clear` (`4.90 × 7.60 m`, reserve row #29) was added as a separate model, **`kit_garage` cannot be widened in place across its `97` Flats lots** without colliding with the `9.75 m` lot rhythm and rear-yard paths (`tools/make_oxgate_flats.py` packs `4.9 × 7.3 m` footprints tightly against the alley). Therefore, treat `kit_garage` as **compact-car / walk-in alley storage** (visually crisp, grounded, zero floating parts, folded side door) and keep `kit_garage_clear` for full-clearance Borg 220 lots; the only real defect to keep in mind for gameplay is that a player driving a Borg 220 into any of the `97` Flats garages will clip mirrors (`-1 cm`) and get exit-probe blocked (`±2.25 m > ±1.90 m`).

## Matching in-game Godot check
- At `(-80, 93)` (`oxgate_flats_ash_0`), drive both a compact sedan and a Borg 220 down the `6.20 m` gravel `Alley` to `GarageN1` (`-32.52, -7.75`) to confirm compact parking works smoothly, verify the west side walk-in door (`1.00 × 2.10 m`) clears cleanly on foot, and confirm `ApronN1` meets the sloped `0.55 m` garage apron cleanly at noon and rain-21.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21), frame GPU ms, or live vehicle turning/dismount physics check (no `.godot/` import cache in this staging worktree; live files remain untouched).
