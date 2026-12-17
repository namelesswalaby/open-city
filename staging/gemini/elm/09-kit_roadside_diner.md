# Row 09 · `kit_roadside_diner` (OutDiner · `oxgate_strip_6e`)

- **Cell · scene · child**: `-64,81` · `mods/base/blocks/oxgate_strip_6e.tscn` · `Buildings/OutDiner`
- **Scene transform**: `Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, -16.8, 0, -13.0)` (local `+Z` recessed front porch faces West toward Elm Street)
- **Source**: `art/kit_roadside_diner.py` (git blob `7044e1399bcf2648222c69f178405f3e79778498`)
- **Reuse count & every use**: **8 live instances** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_1w.tscn` (`1`), `2w` (`1`), `4e` (`1`), `5e` (`1`), `6e` (`1`), `7e` (`1`), `9e` (`1`), `oxgate_edge_e4.tscn` (`1`)
  - `tools/make_oxgate_crossroads.py:33`, `tools/make_oxgate_edge.py:76`
- **Metrics (live untouched GLB)**: `3,276` tris (`1,992` seen across `19` surfaces + `1,284` `solid-colonly`), `190,852` bytes, bbox `9.13 × 18.14 × 5.175 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, stainless corner `h = 1.25 m` + corner glass & chrome door `h = 1.65 m`): [09-kit_roadside_diner_current.jpg](09-kit_roadside_diner_current.jpg)
- Measured front elevation & seated booth sightline section: [09-kit_roadside_diner_drawing.svg](09-kit_roadside_diner_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Keep the stainless corner recognizable in rain. Show the seated sightline through the corner glass and the 1.50 × 2.30 door.*

- **What already works**: The `9.00 × 18.00 m` streamlined stainless-and-enamel diner already frames its `1.50 × 2.30 m` front doorway in `chrome` jambs/header beneath a `1.10 m` sheltered stainless canopy (`lamp_diner` soffit strip + twin chrome corner poles). Inside, the corner booth seat top (`y = 0.62 m`) puts a seated diner's eye (`~1.22 m`) cleanly `+0.22 m` above the `1.00 m` corner window sill with an unobstructed sightline through both front and side corner windows.
- **Human contact & rain silhouette**: The front stainless corner bends meet as flat box edges without vertical fluted trim ribs to catch wet specular highlights in rain, and the swung-in `1.50 × 2.30 m` door leaf lacks a brushed-chrome pull handle.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Add vertical fluted `steel_dark`/`chrome` corner trim ribs along the front stainless corners + vertical `chrome` window-corner posts and a brushed-`chrome` vertical pull handle on the `1.50 × 2.30 m` door leaf so the streamlined stainless corner stays unmistakably recognizable in wet night rain across all 8 live sites.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_6e`, noon & rainy `21:00` with `wet.gdshaderinc`), GPU ms across 8 instances, and interactive booth-seat sightline check with `human_rig`.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single stainless corner fluting & door-pull pass (`8` live instances).
