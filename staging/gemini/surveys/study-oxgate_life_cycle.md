# Reserve Survey — `study-oxgate_life_cycle`

- **Work key**: `study-oxgate_life_cycle` (Reserve index row 43 · 9-model wear family: `oxgate_{house,gate,shed}_{new,old,derelict}`)
- **Live anchor verified**: cell `-70,68` · block `base:oxgate_row_a` (`region.json` turn `0`) · scene [`mods/base/blocks/oxgate_row_a.tscn`](../../mods/base/blocks/oxgate_row_a.tscn) · node `Shed1` (`transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -27.0, 0, -18.0)`)
- **Primary model & source**: `mods/base/models/oxgate_shed_old.glb` · [`art/oxgate.py`](../../art/oxgate.py) · git blob `db6db39283ba84993209762924a257a57ea2222f`
- **Mesh footprint (`oxgate_shed_old`)**: `20,560 B` · `312` triangles (`oxgate_shed_old` `168` tris / 4 materials + `solid-colonly` `144` tris) · bounds `6.04 × 4.606 × 2.975 m`
- **Reuse & references**: `42` total live instances across the 9-model wear family in 6 Oxgate blocks (`oxgate_row_a/b/c`, `oxgate_paddock`, `oxgate_sale_yard`, `oxgate_steves`), including `10` live instances of `oxgate_shed_old`; built by `tools/make_oxgate.py`; zero GDScript node-name references.
- **Proofs**: [current view](study-oxgate_life_cycle_current.jpg) · [measured drawing](study-oxgate_life_cycle_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated floating-geometry defect in `oxgate_shed_old` across all 10 live weathered sheds)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs. path edge**: Across Oxgate's three-stage wear cycle (`new` / `old` / `derelict`), the open-fronted `6.00 × 4.00 m` cart shed (`oxgate_shed_old`) anchors the back of the yard behind the brick-and-weatherboard house and `4.60 m` yard gate. Seen from the street/yard path at `1.65 m` eye height, its wide two-bay timber opening (`2.74 m` clear per bay around the central post, `2.90 m` front height sloping to `2.30 m` rear) frames stacked golden hay bales (`2.40 × 1.80 m`) beneath a whitewashed corrugated lean-to roof.
- **Measured ground contact**: All three front timber posts (`0.16 × 2.90 × 0.16 m` at `x = -2.90, 0.00, +2.90, z = -0.10`), the back/side timber walls (`2.30 m` high), and the lower hay-bale stack (`2.40 × 1.20 × 1.60 m`) sit flush at **`y = 0.00 m`** on the yard grade with crisp shadows in `study-oxgate_life_cycle_current.jpg`.

## Demonstrated problem (one thing to fix)

- **Detached horizontal rust slabs float `4.3 cm` below and `7.4 cm` above the sloped tin roof (`art/oxgate.py:231-232`)**: The corrugated lean-to roof runs as a sloped `0.05 m`-thick beam from `y = 2.95` at `z = +0.30` down to `y = 2.35` at `z = -4.30` (slope `-0.1304 m/m`). However, line 232 places `oxgate_shed_old`'s two `0.90 × 0.06 × 0.70 m` rust patches as flat horizontal `box()` primitives at `y = 2.9 - 0.15 - 0.15 * (z / -4.0)` (wrong baseline and only one-quarter of the roof's fall):
  - **Front rust patch** at `(-1.8, 2.7125, -1.0)`: roof centreline at `z = -1.0` is `y = 2.780 m` (underside `2.755 m`), while the rust box spans `y = 2.6825..2.7425 m` — hanging **completely detached in mid-air `4.3 cm` beneath the ceiling** (clearly visible as a floating brick-red rectangle under the left bay roof in both panels of `study-oxgate_life_cycle_current.jpg`).
  - **Rear rust patch** at `(+1.6, 2.645, -2.8)`: roof centreline at `z = -2.8` is `y = 2.546 m` (top `2.571 m`), while the rust box spans `y = 2.615..2.675 m` — floating **`7.4 cm` above the roof** in thin air.
- **Remedy (staged design note only)**: Replace the two `s.box(...)` calls in `art/oxgate.py:231-232` with `s.beam(...)` patches aligned directly along the roof's true slope `y(z) = 2.95 - 0.60 * (0.3 - z) / 4.6` sitting `+0.025 m` proud of the tin top surface (thickness `0.02 m`) so rust lies flush on the weathered roof across all 10 live `oxgate_shed_old` instances.

## Matching in-game check (Godot)

- Teleport to cell `-70,68` (`oxgate_row_a`), walk through the open yard gate to `Shed1` at `(-27.0, 0, -18.0)`, look up inside the left bay at `1.65 m` eye height to confirm the detached brick-red slab floating under the tin ceiling, and verify the three front posts and hay bales sit cleanly on `y = 0.00`.

## Missing evidence

- Only the primary model `oxgate_shed_old.glb` was rendered in Blender for this family row; `oxgate_house_*`, `oxgate_gate_*`, and `oxgate_shed_{new,derelict}` were inspected via `art/oxgate.py` source only, and no live Godot screenshot was captured.
