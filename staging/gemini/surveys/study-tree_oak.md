# Reserve Survey — `study-tree_oak`

- **Work key**: `study-tree_oak` (Reserve index row 57)
- **Live anchor verified**: cell `75,-60` · block `base:damhead_promenade` (`region.json` turn `0`) · scene [`mods/base/blocks/damhead_promenade.tscn`](../../mods/base/blocks/damhead_promenade.tscn) · node `oak0` (`position = Vector3(35, -0.18, -42)`, `rotation = Vector3(0, 0.0, 0)`)
- **Model & source**: `mods/base/models/tree_oak.glb` · [`art/street.py`](../../art/street.py) (lines 36–48) · git blob `65564b29d2e209d9b48e26b3e7ab5601b584f088`
- **Mesh footprint**: `9,732 B` · `94` triangles (`tree_oak` `94` tris / 3 materials: `bark`, `leaves`, `leaves_dark`; visual-only, zero collider) · bounds `5.675 × 4.603 × 8.400 m`
- **Reuse & references**: `9` direct scene instances (`damhead_terrace.tscn` `5`, `damhead_promenade.tscn` `4`) plus city-wide procedural avenues, parks, and woodlands via `mods/base/ways/west_forest.gd`, `tools/make_blocks.py`, `tools/make_civic.py`, `tools/make_airport.py`, and `tools/make_region.py`.
- **Proofs**: [current view](study-tree_oak_current.jpg) · [measured drawing](study-tree_oak_drawing.svg)
- **Verdict**: `keep` (asymmetric 94-tri broadleaf silhouette, buried `-0.40 m` flared trunk foot, generous `2.50 m` under-crown walk clearance)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs. path edge**: From the road (`100+ m`), `tree_oak` breaks the symmetry of low-poly spheres using a squashed 6-sided main crown (`R = 2.75 m`, `y = 2.50..8.00 m`, `squash = (1.0, 0.88)`) paired with an offset 5-sided side clump (`(-1.5, 0.9)`, `R = 1.45 m`, `y = 2.90..5.50 m`) and a slight trunk lean (`0.03, 0.015`). Along the `damhead_promenade` path edge at `1.65 m` eye height, the lowest foliage tip sits at **`y = 2.50 m`** (`2.32 m` on `damhead_promenade`'s `-0.18 m` placement) — clearing a `1.75 m` pedestrian's head by **`+0.57 to +0.75 m`** while framing the path with darker shaded underside facets (`leaves_dark`).
- **Measured ground contact**: The 5-sided flared bark trunk (`R = 0.42 m` at base tapering to `0.27 m` at `y = 0.50 m` and `0.19 m` at `y = 3.40 m`) starts **`-0.40 m` below model origin (`y = -0.40`)**. Combined with `damhead_promenade.tscn`'s `y = -0.18 m` placement, the flared root anchors **`0.58 m`** below local grade so no downhill side ever hovers on sloped verges or reservoir banks.

## One thing worth keeping

- **Asymmetric crown + buried `-0.40 m` flared trunk at `94` triangles (`art/street.py:36-48`)**: Combining a slight trunk lean, squashed 6-sided canopy, offset 5-sided side bough, dark-underside shading, and a `-0.40 m` buried flared root lets hundreds of street and park oaks rotate freely without reading like identical lollipops or floating on hillsides.

## Matching in-game check (Godot)

- Teleport to cell `75,-60` (`damhead_promenade`), walk along the reservoir path past `oak0` `(35, -0.18, -42)` and `oak3` `(37, -0.18, 4)` at `1.65 m` eye height, verify the flared trunk sits solidly into the sloped turf and confirm the canopy clears `1.75 m` height cleanly overhead.

## Missing evidence

- No live Godot in-engine screenshot of `damhead_promenade` or `west_forest` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/tree_oak.glb`, `art/street.py`, and `mods/base/blocks/damhead_promenade.tscn`.
