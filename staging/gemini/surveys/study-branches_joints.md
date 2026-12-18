# Reserve Survey — `study-branches_joints`

- **Work key**: `study-branches_joints` (Reserve index row 91)
- **Live anchor verified**: cell `67,-53` · block `base:branches_e1` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_e1.tscn`](../../mods/base/blocks/branches_e1.tscn) · node `Approaches` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 49.59, 0)`)
- **Model family & source**: 5-model upper-approach joint family (`branches_joint_e1`, `branches_joint_e2`, `branches_joint_e4`, `branches_joint_w2`, `branches_joint_w4`; primary surveyed: `mods/base/models/branches_joint_e1.glb`) · [`art/branches_joins.py`](../../art/branches_joins.py) (lines 1–99) · git blob `cd01e7098dacf4615957d4771380f6d5af4735ba`
- **Mesh footprint (`branches_joint_e1.glb`)**: `62,052 B` · `1,116` triangles (`UpperApproachE1` `708` tris / 3 materials + `solid-colonly` `408` tris covering all 11 stacked stone floor slabs and soffits) · bounds `27.60 × 30.00 × 40.64 m`
- **Reuse & references**: `5` live instances across the 5-model family (`branches_e1`, `branches_e2`, `branches_e4`, `branches_w2`, `branches_w4`); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_joints_current.jpg) · [measured drawing](study-branches_joints_drawing.svg)
- **Verdict**: `keep` (clean 11-storey stacked upper bank-approach landings bridging omitted family-home bays cleanly out to the `84.6 m` skewed river-crossing line on floors 1–5 and stepping back along the exact wing contour on floors 6–11)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: On `branches_e1`, `branches_joint_e1` spans `30.00 m` north–south (`z = +30..+60 m`, filling omitted bay `i = 0`) and `27.60 m` east–west (`x = -84.6..-57.0 m`) across floors `1–5` (`y = 5.08..25.40 m` local above `49.59 m`, `H = 3.80 m` clear ceiling per level, recessed linear ceiling lamps every `6.0 m`), delivering a completely unobstructed **`27.6 × 30.0 m` open bridge-approach concourse** (`6.0 m` brass-margined crossing route on the companion `E2`/`E4`/`W2`/`W4` siblings). Above the river crossing (`floors 6–11`), the landings step back cleanly to match the tapered outer wing contour (`cuts(contour, ...)`, `art/branches_joins.py:57-67`), leaving no overhanging dead ledges.
- **Sightlines on both sides at `1.65 m` eye height**: Standing on any floor's `3.80 m`-tall stone concourse (`study-branches_joints_current.jpg` right panel), the open deck gives completely unobstructed views west (`-X`) straight onto the skewed `branches_n_end` crossing deck and river arch, and east (`+X`) directly into the residential gallery ring and lift cores.

## One thing worth keeping

- **Contour-clipped multi-level bank-to-bridge joinery**: Extending floors 1–5 seamlessly out to the exact `84.6 m` bank line with recessed `6 m` ceiling lamps while trimming floors 6–11 precisely to the stepped wing silhouette (`art/branches_joins.py:54-67`) eliminates awkward stubs across all 5 bank-junction towers.

## Matching in-game check (Godot)

- Teleport to cell `67,-53` (`branches_e1`), walk onto the level-2 west approach deck (`y = 54.67 m` world, `x = -84.6..-57, z = +30..+60`) at `1.65 m` eye height to confirm flush `0.00 m` floor join to `branches_north`, `3.80 m` illuminated soffit clearance, and stepped upper landings above floor 6.

## Missing evidence

- No live Godot in-engine screenshot of `branches_e1` (or its 4 family siblings `e2`/`e4`/`w2`/`w4`) was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_joint_e1.glb`, `art/branches_joins.py`, and `mods/base/blocks/branches_e1.tscn`.
