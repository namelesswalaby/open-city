# Reserve Survey — `study-pharma_hall`

- **Work key**: `study-pharma_hall` (Reserve index row 61)
- **Live anchor verified**: cell `-10,-82` · block `base:wendwater_b2` (`region.json` turn `0`) · scene [`mods/base/blocks/wendwater_b2.tscn`](../../mods/base/blocks/wendwater_b2.tscn) · node `Hall1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0, 22.0)`)
- **Model & source**: `mods/base/models/pharma_hall.glb` · [`art/pharma_works.py`](../../art/pharma_works.py) (lines 143–182) · git blob `bf1c1289768f374f97e917aae8b02a557e56bd59`
- **Mesh footprint**: `81,960 B` · `1,392` triangles (`pharma_hall` + `solid-colonly` on the `80 × 40 × 12 m` main box) · bounds `80.20 × 41.30 × 15.30 m`
- **Reuse & references**: `8` live instances across Wendwater Laboratories production blocks; zero GDScript node-name references.
- **Proofs**: [current view](study-pharma_hall_current.jpg) · [measured drawing](study-pharma_hall_drawing.svg)
- **Verdict**: `keep` (grounded `80 × 40 m` industrial cladding mass, well-spaced `5.75 m` bollard pairs framing `5.0 m` roller doors, sheltered staff door)

## Direct answer to the Reserve question

> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Operating points**: Facing the south lorry apron (`+z` at `z = 0.00`), `pharma_hall` separates heavy freight from staff access cleanly: three shut `5.00 × 5.50 m` sectional roller doors at `x = -26.0, 0.0, +26.0 m` serve yard lorries, while a glazed `1.20 × 2.20 m` staff entrance sits between the center and east bays at `x = +13.0 m`.
- **Tightest clearance at human height**: At the staff door (`x = +13.0`), the cantilevered `2.00 × 1.20 m` steel canopy sits at **`y = 2.39 m`** underside (`2.45 ± 0.06 m`, clearing a `1.75 m` person by `+0.64 m` and `1.65 m` eye height by `+0.74 m`). At each `5.00 m` roller door, the paired yellow protective bollards (`0.25 × 1.20 × 0.25 m` at `dx = ±3.00 m, z = +0.60 m`) provide **`5.75 m` clear lateral width** (`+0.75 m` wider than the door leaf, `+3.20 m` wider than a `2.55 m` lorry). All walls and bollards sit flush at `y = 0.00`.

## One thing worth keeping

- **Clean industrial bay hierarchy & flush ground seating (`art/pharma_works.py:143-182`)**: Pairing `3.0 m` horizontal cladding seams, a `1.8 m` navy corporate fascia with teal stripe & Wendwater mark, protective yellow bollards spaced outside the `5.0 m` door jambs (`5.75 m` clear), and a distinct canopied `1.20 × 2.20 m` staff entry makes an `80 × 40 m` industrial shed read sharply at both yard and road distance in `1,392` triangles.

## Matching in-game check (Godot)

- Teleport to cell `-10,-82` (`wendwater_b2`), walk along the south face of `Hall1` `(0, 0, 22)` past the center roller door and the `x = +13.0` staff canopy at `1.65 m` eye height, confirming flush `y = 0.00` seating for the main hall and all six yellow bollards, plus clean headroom under the `2.39 m` steel canopy.

## Missing evidence

- No live Godot in-engine screenshot of `wendwater_b2` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/pharma_hall.glb`, `art/pharma_works.py`, and `mods/base/blocks/wendwater_b2.tscn`.
