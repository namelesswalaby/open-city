# Reserve Survey — `study-haul_road`

- **Work key**: `study-haul_road` (Reserve index row 71)
- **Live anchor verified**: cell `74,54` · block `base:quarry_gate` (`region.json` turn `0`) · scene [`mods/base/blocks/quarry_gate.tscn`](../../mods/base/blocks/quarry_gate.tscn) · node `HaulRoad1` (`transform = Transform3D(0.24999, -0.00842, 0, 0.00211, 0.99996, 0, 0, 0, 1, -37.5, 0, 44.0)`)
- **Model & source**: `mods/base/models/haul_road.glb` · [`art/quarry_works.py`](../../art/quarry_works.py) (lines 449–460) · git blob `278e18d9648746407ae54b212e01690eac36ad06`
- **Mesh footprint**: `28,360 B` · `492` triangles (`haul_road` `492` tris / 2 materials; visual-only, NO collider — rides directly on terrain ground collider as documented in `tools/model_audit.py:53`) · bounds `100.0 × 10.0 × 0.04 m`
- **Reuse & references**: `4` live instances chained end-to-end across `quarry_gate.tscn` (`HaulRoad1`–`HaulRoad4`, each scaled `0.25×` along X = `25.0 m` pitched to terrain slope along `z = +44.0`); built by `tools/make_quarry_works.py:114,283`; audited by `tools/model_audit.py:53`; viewed by `tools/quarry_rim_views.json` and `tools/quarry_station.gd:509`.
- **Proofs**: [current view](study-haul_road_current.jpg) · [measured drawing](study-haul_road_drawing.svg)
- **Verdict**: `keep` (clean `10.0 m`-wide crushed-limestone haul track with paired lorry wheel ruts sitting `4 cm` over the terrain collider, providing wide two-way haul and verge clearance through the quarry gate)

## Direct answer to the Reserve question

> *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance.*

- **Vehicle sweep**: `haul_road` is a `10.00 m` wide crushed-stone bed (`z = -5.00..+5.00 m`, `y = 0.01..0.04 m`) scored with four `0.60 m`-wide darker wheel-rut bands centered at `z = ±3.20 m` and `z = ±1.40 m` (`1.80 m` track gauge per lane, matching the `2.50 m`-wide `quarry_lorry` across two opposing haul lanes centered at `z = ±2.30 m`). Two passing `2.50 m` tipper lorries occupy `2 × 2.50 m = 5.00 m`, leaving **`2.10 m` central passing gap** between truck bodies and **`1.45 m` clear gravel shoulder** outside each outer wheel track (`z = ±3.55..±5.00 m`).
- **Nearest pedestrian crossing & tightest clearance**: On `quarry_gate.tscn`, the four pitched `25.0 m` road segments run along `z = +44.0` from the west entrance (`Gates` at `x = -46.0, z = +44.0`) past `Weighbridge` (`x = -24.0, z = +41.5`) and `Hut` (`x = -24.0, z = +37.0`) into the quarry bench. There is no formal striped pedestrian crossing on the working quarry track; the tightest pinch for a walker crossing between `Hut` (`z = +37.0`) and the road is the **`1.50 m`–`2.00 m` apron strip** between the weighbridge hut frontage and the `Weighbridge` deck edge (`z = +41.5`), where a `2.50 m` lorry checking onto the scale passes immediately beside the weighman's window (`1.65 m` eye height has uninterrupted sightlines down the straight `100 m` approach).

## One thing worth keeping

- **Pitched modular ground-hugging track**: Scaling the `100 × 10 m` visual-only chip-and-rut strip into four `25 m` terrain-pitched segments (`quarry_gate.tscn`) keeps the `4 cm` limestone gravel and dark tyre ruts seated cleanly over sloping ground without collider snagging or Z-fighting.

## Matching in-game check (Godot)

- Teleport to cell `74,54` (`quarry_gate`), stand at the west gate (`-46, 0, 44`) looking east along `HaulRoad1`–`HaulRoad4` at `1.65 m` eye height to confirm the four dark wheel ruts read smoothly across all four `25 m` sloped segments without clipping or floating past `Weighbridge` (`-24, 0, 41.5`).

## Missing evidence

- No live Godot in-engine screenshot of `quarry_gate` terrain-slope fit was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/haul_road.glb`, `art/quarry_works.py`, and `mods/base/blocks/quarry_gate.tscn`.
