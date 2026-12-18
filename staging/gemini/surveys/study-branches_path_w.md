# Reserve Survey — `study-branches_path_w`

- **Work key**: `study-branches_path_w` (Reserve index row 94)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `WestRiverWalk` (`transform = Transform3D(1,0,0,0,1,0,0,0,1,-142,-49.590,0)`)
- **Model & source**: `mods/base/models/branches_path_w.glb` · [`art/branches_paths.py`](../../art/branches_paths.py) (lines 1–80) · git blob `d6a85b527a3fabf86abfd1c96c5fa77e8de7425c`
- **Mesh footprint**: `1,252,556 B` · `21,268` triangles (`RiverWalkW` `18,208` tris / 12 materials + `solid-colonly` `3,060` tris covering all 232 stone deck segments, riverside guardrails along the steep turn, and six inland tree trunks) · bounds `115.643 × 643.017 × 7.779 m`
- **Reuse & references**: `1` live instance (`branches_north.tscn`, running `643 m` north–south along the west riverbank beneath both arches); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_path_w_current.jpg) · [measured drawing](study-branches_path_w_drawing.svg)
- **Verdict**: `keep` (continuous `4.0 m`-wide west riverbank walk with deep `2.4 m` retaining walls, `1.07 m` brass-capped riverside guardrails + lamp posts, dual brass margins, and bank-side trees strictly offset clear of the walking deck)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: Across all `232` surveyed intervals (`643.0 m` north–south beneath both Branches river arches), `branches_path_w` provides a uniform **`4.00 m` clear deck width** (`-2.00..+2.00 m`, narrowed only `8 cm` at the inner edge of the riverside guardrail posts at `x = +1.92 m` along steep-drop intervals `i = 7..13` and `23..32` -> **`3.86 m` tightest clear tread** between the inland tile border and the `1.07 m` brass-capped green railing). Through the northern planted bend (`i = 5..38`), dual `9 mm` flush brass wayfinding lines (`x = ±1.71 m`) frame a `3.36 m` central path, while all six spreading trees and shrub mounds sit at `x - 3.75 m` (`1.75 m` clear inland of the deck edge) so zero trunk or root encroaches onto the walk.
- **Sightlines on both sides at `1.65 m` eye height**: Walking north–south along the guarded bend (`study-branches_path_w_current.jpg` right panel), the `1.07 m` brass rail sits `0.58 m` below `1.65 m` eye height (`lamp` bollards `1.24 m`), preserving panoramic views east (`+X`) across the `320 m` river and twin arches while framing layered low trees and foliage mounds immediately to the west (`-X`).

## One thing worth keeping

- **Guarded planted river-bend detailing**: Upgrading the exposed west-bank turn (`i = 5..38`) with a `2.40 m` stone retaining wall, `1.07 m` solid green-and-brass waterside railings with rhythmic lamp posts, flush dual brass path lines, and bank-side trees planted cleanly off-tread makes the west waterfront promenade both safe and scenic.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), descend to `WestRiverWalk` (`x ≈ -142, z ≈ -80, y ≈ +4` world) at `1.65 m` eye height to confirm the `3.86 m` guarded tread along the riverside rail, `2.40 m` solid retaining wall, off-path trees, and clear sightlines under both parabolic arches.

## Missing evidence

- No live Godot in-engine screenshot of `WestRiverWalk` against the west riverbank terrain mesh was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_path_w.glb`, `art/branches_paths.py`, and `mods/base/blocks/branches_north.tscn`.
