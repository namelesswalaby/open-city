# Reserve Survey — `study-tree_pine`

- **Work key**: `study-tree_pine` (Reserve index row 51)
- **Live anchor verified**: cell `75,-60` · block `base:damhead_promenade` (`region.json` turn `0`) · scene [`mods/base/blocks/damhead_promenade.tscn`](../../mods/base/blocks/damhead_promenade.tscn) · node `pine1` (`position = Vector3(16, -0.18, -28)`, `rotation = Vector3(0, 0.71, 0)`)
- **Model & source**: `mods/base/models/tree_pine.glb` · [`art/street.py`](../../art/street.py) · git blob `65564b29d2e209d9b48e26b3e7ab5601b584f088`
- **Mesh footprint**: `9,156 B` · `92` triangles (`tree_pine` `92` tris / 3 materials: `bark`, `leaves`, `leaves_dark`; visual-only, zero collider) · bounds `3.984 × 4.600 × 10.400 m`
- **Reuse & references**: `17` direct scene instances (`damhead_terrace.tscn` `9`, `damhead_promenade.tscn` `8`) plus city-wide procedural forest & roadside distribution via `mods/base/ways/west_forest.gd`, `tools/make_region.py`, `tools/make_blocks.py`, `tools/make_airport.py`, and `tools/make_oxgate_edge.py`.
- **Proofs**: [current view](study-tree_pine_current.jpg) · [measured drawing](study-tree_pine_drawing.svg)
- **Verdict**: `keep` (crisp 92-tri conifer silhouette, buried `-0.40 m` root skirt for slopes, shaded skirt undersides)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs. path edge**: From the road (`100+ m`), `tree_pine`'s three stacked 6-sided conical needle skirts (`radius 2.30 m / 1.75 m / 1.20 m`, rotated `17°` per tier to break symmetry, rising to `10.00 m`) read unmistakably as a conifer against sky and reservoir ridges. Up close along the `damhead_promenade` path edge (`1.65 m` eye height), each skirt's inverted dark-green underside (`leaves_dark`) creates clean volumetric depth without high poly cost, and the outer rim of the lowest skirt sits at `y = 2.00 m` (`1.82 m` on `damhead_promenade`'s `-0.18 m` placement), staying above human eye height (`1.65 m`) while the lowest inner tip drops to `1.40 m` around the trunk.
- **Measured ground contact**: The 5-sided bark trunk (`R = 0.26 m` at base tapering to `0.17 m` at `y = 0.60 m` and `0.10 m` at `y = 4.00 m`) starts **`-0.40 m` below model origin (`y = -0.40`)**. Combined with `damhead_promenade`'s `-0.18 m` placement, the trunk anchors **`0.58 m`** into sloped terrain so no uphill/downhill side ever floats above the bank.

## One thing worth keeping

- **`-0.40 m` buried root taper and shaded skirt undersides at `92` triangles (`art/street.py:50-58`)**: Extending the 5-sided trunk `0.40 m` below `y = 0.00` prevents floating tree roots on every sloped moor, hill, and reservoir bank across the map, while pairing `leaves` tops with `leaves_dark` skirt undersides keeps one of the highest-count props in the city crisp and cheap.

## Matching in-game check (Godot)

- Teleport to cell `75,-60` (`damhead_promenade`), walk along the reservoir bank past `pine1` `(16, -0.18, -28)` and `pine2` `(15, -0.18, -25)` at `1.65 m` eye height, verify the trunk base seats cleanly into the sloped turf with zero floating root edge, and confirm per-tree leaf tinting reads cleanly against the reservoir sky.

## Missing evidence

- No live Godot in-engine screenshot of `damhead_promenade` or `west_forest` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/tree_pine.glb`, `art/street.py`, and `mods/base/blocks/damhead_promenade.tscn`.
