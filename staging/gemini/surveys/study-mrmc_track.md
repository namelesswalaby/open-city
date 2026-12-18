# Reserve Survey — `study-mrmc_track`

- **Work key**: `study-mrmc_track` (Reserve index row 86)
- **Live anchor verified**: cell `-73,3` · block `base:mrmc_b4` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_b4.tscn`](../../mods/base/blocks/mrmc_b4.tscn) · node `Track1` (`transform = Transform3D(1.0, 0, 0.0, 0, 1, 0, -0.0, 0, 1.0, 0.0, 0.0, 0.0)`)
- **Model & source**: `mods/base/models/mrmc_track.glb` · [`art/mrmc.py`](../../art/mrmc.py) (lines 360–393) · git blob `f302daabae7014010f89d2aba9dbc0426c79bac4`
- **Mesh footprint**: `73,464 B` · `1,284` triangles (`mrmc_track` `1,284` tris / 5 materials; visual-only `solid_name=None`, rides flat over the grass block collider) · bounds `88.559 × 60.60 × 0.08 m`
- **Reuse & references**: `2` live instances (`mrmc_b4.tscn`, `mrmc_c4.tscn`); built by `tools/make_mrmc.py:62`; zero GDScript node-name references.
- **Proofs**: [current view](study-mrmc_track_current.jpg) · [measured drawing](study-mrmc_track_drawing.svg)
- **Verdict**: `keep` (crisp `88.6 × 60.6 m` oval autonomous test circuit with `8.0 m` tarmac width, white straight edges, alternating amber-and-white bend kerbs, and checkered start grid sitting cleanly `5–8 cm` over turf)

## Direct answer to the Reserve question

> *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance.*

- **Vehicle sweep**: `mrmc_track` forms a `28.0 m`-straight + `26.0 m`-centerline-radius oval (`88.6 × 60.6 m` outer footprint, `8.00 m` clear carriageway between edge lines / `8.60 m` tarmac slab, `y = 0.01..0.05 m`, bend kerbs up to `y = 0.09 m`). On `mrmc_b4.tscn`, three `2.10 m`-wide `mrmc_van` units (`Van1`, `Van2`, `Van3`) and three `1.70 m`-wide `mrmc_robot` units (`Robot1`, `Robot2`, `Robot3`) sit staggered around the centerline (`r = 26.0 m`), leaving **`2.95 m` clear tarmac on both flanks** of each `2.10 m` autonomous van (`3.15 m` beside each `1.70 m` robot) and **`17.0 m`+ longitudinal spacing** between consecutive test units (`Van1` at `x = -14` to `Robot1` at `x = +6`).
- **Nearest pedestrian crossing & tightest clearance**: The fenced test-track paddock has no formal zebra crossing; pedestrians approach across the level grass infield or outer verge (tightest outer setback **`5.7 m`** east/west between the track's outer edge at `x = ±44.3 m` and the `±50 m` block perimeter fence, and **`10.0 m`** north/south to `Lamp1`/`Lamp2` at `z = ±40.0 m`). At `1.65 m` eye height, the low `8 cm` bend kerbs keep the entire oval and every test vehicle unobstructed in view.

## One thing worth keeping

- **Instant autonomous-proving-ground legibility**: Alternating amber-and-white raised bend kerbs (`0.60 m` wide on the `r = 26 m` curves) contrasted with crisp white straight lines and a four-square checkered start grid at `z = -26 m` make `mrmc_b4`/`c4` read unmistakably as a live vehicle proving track from both ground level and above.

## Matching in-game check (Godot)

- Teleport to cell `-73,3` (`mrmc_b4`), walk around the north straight (`z = -26`) past the start line and `Van2` `(14, 0, -26)` at `1.65 m` eye height to confirm the tarmac loop, amber-and-white bend kerbs, and checkered start grid sit cleanly flush over the green turf with `2.95 m` flank clearance beside the vans.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_b4` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/mrmc_track.glb`, `art/mrmc.py`, and `mods/base/blocks/mrmc_b4.tscn`.
