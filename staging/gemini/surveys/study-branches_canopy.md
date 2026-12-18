# Reserve Survey — `study-branches_canopy`

- **Work key**: `study-branches_canopy` (Reserve index row 90)
- **Live anchor verified**: cell `62,-51` · block `base:branches_w2` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_w2.tscn`](../../mods/base/blocks/branches_w2.tscn) · node `WestHallTrees` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 59.75, -90)`)
- **Model & source**: `mods/base/models/branches_canopy.glb` · [`art/branches_canopy.py`](../../art/branches_canopy.py) (lines 1–134) · git blob `73d7c87e9065c96ca06114bcd4da403c9cf2d6ae`
- **Mesh footprint**: `3,938,272 B` · `57,660` triangles (`WestCanopy` `56,164` tris / 10 materials + `solid-colonly` `1,496` tris covering all 28 raised stone planter bases and tree trunks only — canopies and overhead vines non-solid) · bounds `115.676 × 57.954 × 3.793 m`
- **Reuse & references**: `1` live instance (`branches_w2.tscn`); ambient canopy audio mapped in `tools/make_branches_sounds.py:187` and `tools/sounds.py:98`; zero GDScript node-name mutations.
- **Proofs**: [current view](study-branches_canopy_current.jpg) · [measured drawing](study-branches_canopy_drawing.svg)
- **Verdict**: `keep` (lush indoor-garden canopy of 28 brass-and-oak-rimmed stone beds and 13 ceiling vine troughs enforcing a `> 6.2 m` clear through-route and `>= 2.62 m` overhead foliage clearance above the third-floor crossing deck)

## Direct answer to the Reserve question

> *Check the canopy silhouette from the lower path and measure clearance above the nearest landing.*

- **Canopy silhouette from the lower path (`1.65 m` eye height)**: Standing on the third-floor crossing landing (`y = 59.75 m` world / `y = 0.00 m` local), 28 elliptical raised planters (`0.47 m` oak-capped stone rims with brass collar bands, radii `1.22–2.20 m`) and forked multi-tier spreading trees (`crowns y = 2.15..3.79 m`) frame a broad, unbroken diagonal promenade (`z = 11.998 + 0.172·x`). Build-time assertion `assert abs(z - 12 - 0.172*x) > 3.1 + r` (`art/branches_canopy.py:121`) guarantees at least **`6.20 m` clear walkable width** along the entire skewed through-route, leaving sightlines wide open under the spreading branches between `y = 0.47 m` bed rims and `y = 2.15 m` lower leaf tiers.
- **Measured clearance above the nearest landing**: All 13 ceiling-mounted hanging vine troughs (`y = 3.43..3.665 m`, anchored to the `3.80 m` ceiling soffit via brass hanger posts `y = 3.66..3.80 m`) drop their longest trailing shoots to **`y >= 2.62 m`** (`3.32 - 0.70 = 2.62 m` minimum tip height, `art/branches_canopy.py:102`), preserving **`>= 0.87 m` clear headroom above a `1.75 m` walker** (`>= 0.97 m` above `1.65 m` eye height), while tree limb forks clear **`y >= 2.15 m`** (`+0.40 m` above head height) strictly outside the solid planter bases.

## One thing worth keeping

- **Parametrically enforced walkway & headroom clearance**: Enforcing both horizontal path margin (`> 3.1 m + r` from centerline) and overhead trailing-vine clearance (`>= 2.62 m`) directly in `art/branches_canopy.py` delivers a richly layered botanical hall (`28` planted beds + `13` ceiling vine runs) without a single pinched walkway or face-height branch snag.

## Matching in-game check (Godot)

- Teleport to cell `62,-51` (`branches_w2`), ride up to the third-floor crossing hall (`y = 59.75 m, z = -90`) and walk along the diagonal brass-edged through-route at `1.65 m` eye height to confirm `> 6.2 m` clear floor width, grounded stone/oak beds, and `>= 2.62 m` clearance under every hanging vine trough.

## Missing evidence

- No live Godot in-engine screenshot of `branches_w2` (showing `WestHallTrees` beneath the `3.80 m` gallery ceiling soffit) was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_canopy.glb`, `art/branches_canopy.py`, and `mods/base/blocks/branches_w2.tscn`.
