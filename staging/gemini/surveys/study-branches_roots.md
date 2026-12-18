# Reserve Survey — `study-branches_roots`

- **Work key**: `study-branches_roots` (Reserve index row 96)
- **Live anchor verified**: cell `62,-53` · block `base:branches_w1` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_w1.tscn`](../../mods/base/blocks/branches_w1.tscn) · node `FootingScreen` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)`)
- **Model & source**: `mods/base/models/branches_roots.glb` · [`art/branches_shore.py`](../../art/branches_shore.py) (lines 79–117) · git blob `6d4f761980b1cad65a4357de8de11d881e6f0fae`
- **Mesh footprint**: `2,263,608 B` · `39,264` triangles (`WestRootScreen` `36,936` tris / 6 materials + `solid-colonly` `2,328` tris covering the entire `171 × 120 m` perimeter boundary wall) · bounds `172.86 × 121.86 × 20.583 m`
- **Reuse & references**: `1` live instance (`branches_w1.tscn`, enclosing the structural base beneath West 1's elevated transit station); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_roots_current.jpg) · [measured drawing](study-branches_roots_drawing.svg)
- **Verdict**: `keep` (terrain-following `171 × 120 m` ventilated green-slatted perimeter footing screen capped in brass with clustered outward shrubs and deep `3.55 m` subterranean skirt so zero bay ever floats above the sloping riverbank)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs. path edge**: Enclosing the full `171.0 × 120.0 m` (`x = ±85.5 m, z = ±60.0 m`) structural footing footprint beneath West 1's elevated station, `branches_roots` follows the underlying `region.json` bank terrain continuously in `3.0 m` bays (`art/branches_shore.py:84-105`), rising smoothly `~17 m` up the sloping west riverbank. From the adjacent road and waterfront path (`study-branches_roots_current.jpg`), the enclosure reads as a refined `3.25 m`-tall architectural plinth screen rather than a blank concrete wall: a `3.85 m` green-tile lower retaining wall topped by an open `0.87 m`-tall slatted green ventilation frieze (`8` slats per `3 m` bay between `0.24 m` posts), a continuous `0.11 m` brass coping rail at `+3.25 m` above grade, and rhythmic clusters of three-tier evergreen shrubs planted along the outer face (`3` out of every `5` bays).
- **Measured ground contact**: Every `3.0 m` bay queries exact `region.json` terrain height at both corner posts (`y`, `h`), sets the top coping at `max(y, h) + 3.25 m`, and extends the lower tile wall and `6.80 m`-deep solid collider (`top - 6.80 m`, i.e., **`3.55 m` below natural grade**, lines 97–100) deep into the bank slope — guaranteeing solid ground contact with zero daylight undercut even across the steepest bank contours.

## One thing worth keeping

- **Ventilated terrain-following station footing enclosure**: Combining a `3.55 m`-embedded sloped tile retaining plinth, an `0.87 m` upper green-slatted ventilation band, continuous brass coping, and outward evergreen shrub clusters cleanly seals the undercroft beneath West 1 while softening `582 m` of perimeter frontage.

## Matching in-game check (Godot)

- Teleport to cell `62,-53` (`branches_w1`), walk around the ground-level perimeter of `FootingScreen` (`x = ±85.5, z = ±60`) at `1.65 m` eye height to confirm the tile plinth embeds cleanly into the sloping ground, the slatted ventilation band sits above eye level (`~2.4–3.25 m`), and the clustered shrubs read cleanly along the outer face.

## Missing evidence

- No live Godot in-engine screenshot of `FootingScreen` against the sloping West 1 bank mesh was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_roots.glb`, `art/branches_shore.py`, and `mods/base/blocks/branches_w1.tscn`.
