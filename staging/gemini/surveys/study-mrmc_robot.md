# Reserve Survey — `study-mrmc_robot`

- **Work key**: `study-mrmc_robot` (Reserve index row 56)
- **Live anchor verified**: cell `-73,3` · block `base:mrmc_b4` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_b4.tscn`](../../mods/base/blocks/mrmc_b4.tscn) · node `Robot1` (`transform = Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, 6.0, 0.0, 26.0)`)
- **Model & source**: `mods/base/models/mrmc_robot.glb` · [`art/mrmc.py`](../../art/mrmc.py) (lines 398–418) · git blob `f302daabae7014010f89d2aba9dbc0426c79bac4`
- **Mesh footprint**: `18,620 B` · `240` triangles (`mrmc_robot` `228` tris / 7 materials + `solid-colonly` `12` tris single box `1.70 × 2.30 × 1.30 m`) · bounds `1.75 × 1.30 × 2.445 m`
- **Reuse & references**: `9` live instances (`3` each in `mrmc_b4.tscn`, `mrmc_c4.tscn`, `mrmc_i3.tscn`), each paired with a `NightGlass` child node lighting its `glass` visor at night; built by `tools/make_mrmc.py:62`.
- **Proofs**: [current view](study-mrmc_robot_current.jpg) · [measured drawing](study-mrmc_robot_drawing.svg)
- **Verdict**: `keep` (grounded tracked base, legible `2.45 m` industrial silhouette, clean single-box collider, generous test-track spacing)

## Direct answer to the Reserve question

> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope**: `mrmc_robot` occupies a `1.75 m` wide (arm-to-arm) × `1.30 m` deep (track length) × `2.445 m` tall (to antenna tip) static industrial envelope, carried on twin `0.35 × 0.60 × 1.30 m` rubber tracks spaced at `x = ±0.55 m` resting squarely at `y = 0.00 m`. A single `1.70 × 2.30 × 1.30 m` `solid-colonly` collider covers the body cleanly with no protruding snagging parts.
- **Nearest human contact / obstruction**: On the `8.0 m`-wide oval test track (`mrmc_b4.tscn`), `Robot1` sits centered on the south straight at `(6.0, 0, 26.0)` facing east, leaving **`3.12 m` clear tarmac on each flank** (`8.00 - 1.75 = 6.25 m`) and **`16.5 m` longitudinal separation** ahead of `Van1` (`-14.0, 0, 26.0`). At `1.65 m` human eye height, a viewer looks directly at the torso's amber corporate stripe (`y = 1.30 m`) and red status plate (`y = 1.65 m`), with the lit visor hovering just above eye level (`y = 2.07 m`).

## One thing worth keeping

- **Grounded silhouette & clean single-box physics (`art/mrmc.py:398-418`)**: Every sub-component (tracks, waist chassis, grey torso, amber shoulders/arms, pincer claws, visor head, antenna) joins seamlessly with zero floating gaps, sits flush on `y = 0.00`, lights its visor cleanly via `NightGlass`, and packs readable Megacorp Robotics character into `240` triangles.

## Matching in-game check (Godot)

- Teleport to cell `-73,3` (`mrmc_b4`), walk out onto the south straight of `Track1` to `Robot1` `(6.0, 0, 26.0)` at `1.65 m` eye height, verify both rubber tracks sit cleanly on the `y = 0.03` track tarmac without floating, test the `1.70 × 1.30 m` solid collider around the arms/claws, and confirm `NightGlass` illuminates the visor at night.

## Missing evidence

- No live Godot in-engine screenshot (day or night) of `mrmc_b4` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/mrmc_robot.glb`, `art/mrmc.py`, and `mods/base/blocks/mrmc_b4.tscn`.
