# Reserve Survey — `study-branches_cores`

- **Work key**: `study-branches_cores` (Reserve index row 52)
- **Live anchor verified**: cell `67,-53` · block `base:branches_e1` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_e1.tscn`](../../mods/base/blocks/branches_e1.tscn) · node `WestCores` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 49.59, 0)`)
- **Model & source**: `mods/base/models/branches_cores.glb` · [`art/branches_rings.py`](../../art/branches_rings.py) (blob `db5fe988a745f6bca2a12d9fc8caa523ac453a08`, calling `connection()` in [`art/branches_homes.py`](../../art/branches_homes.py) blob `6c3faae8`)
- **Mesh footprint**: `2,528,844 B` · `46,488` triangles (`TwinCores` `41,424` tris / 8 materials + `solid-colonly` `5,064` tris) · bounds `13.04 × 110.15 × 75.14 m`
- **Reuse & references**: `16` live instances (`2` per tower block across all 8 tower blocks `branches_e1..e4`, `branches_w1..w4`, rotated `180°` with positive scale for the east pair); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_cores_current.jpg) · [measured drawing](study-branches_cores_drawing.svg)
- **Verdict**: `keep` (clean 12-storey vertical circulation core with legible stair portals, brass handrails, and exact `5.08 m` landing register)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Connection in section (`branches_e1.tscn` · `WestCores` at `y = 49.59 m`)**: Each `branches_cores` asset packs a north and south `13.0 × 12.0 m` core (`x = -54..-41`, `z = ±43..±55`) running continuously `75.14 m` vertically from the lower station platform (`y = -15.24 m`, i.e. `-3 × STOREY`) through `12` residential gallery levels (`y = 0.00` to `y = +55.88 m`, exact `5.08 m` pitch, `28` walkable flights). Every floor opens directly onto the gallery end link (`z = ±55`) via a `4.38 m` wide × `3.22 m` tall green-and-brass framed portal (`x = 7.12..11.50` in core-local coords) clear of the adjacent twin lift lobbies (`x = 0..7.12`).
- **Next level visibility at eye height (`1.65 m`)**: As shown clearly in the close-up right panel of `study-branches_cores_current.jpg`, standing at `1.65 m` eye height on any gallery landing looking into the `4.38 × 3.22 m` portal, both the ascending brass-railed switchback flight to the next storey (`+5.08 m`) and the descending flight to the storey below (`-5.08 m`) are immediately legible in direct sightline, illuminated by recessed ceiling strips over each landing and mid-landing.

## One thing worth keeping

- **Unified 12-storey positive-scale twin-core geometry (`art/branches_homes.py:228-260`, `art/branches_rings.py:14-20`)**: Keeping both lift shafts and all `28` walkable switchback flights strictly inside each `13 × 12 m` bay (`x = -54..-41, z = ±43..±55`) guarantees zero protrusion into the `500 mm` station platform clearance and plugs cleanly into every `branches_r1..r4` core cutout across all `16` live tower cores.

## Matching in-game check (Godot)

- Teleport to cell `67,-53` (`branches_e1`), walk along the south end gallery to `WestCores` (`x ≈ -47, z ≈ +55`), enter the `4.38 × 3.22 m` green-and-brass portal, and climb one full switchback flight (`+5.08 m`) verifying smooth stair collision (`solid-colonly`), flush landing alignment with the next `branches_r*` ring, and clear visibility of upper/lower flights.

## Missing evidence

- No live Godot in-engine screenshot of `branches_e1` stairs was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_cores.glb`, `art/branches_rings.py`, `art/branches_homes.py`, and `mods/base/blocks/branches_e1.tscn`.
