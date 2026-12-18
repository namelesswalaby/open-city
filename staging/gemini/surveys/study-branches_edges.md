# Reserve Survey — `study-branches_edges`

- **Work key**: `study-branches_edges` (Reserve index row 67)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `Ends1` (`transform = Transform3D(1,0,0,0,1,0,0,0,1,0,0.000,0)`)
- **Model family & source**: 8-model bank-edge/crown family (`branches_n_end`, `branches_s_end`, `branches_crown_n`, `branches_crown_s`, `branches_edge_e`, `branches_edge_w`, `branches_roof_e`, `branches_roof_w`; primary surveyed: `mods/base/models/branches_n_end.glb`) · [`art/branches_span.py`](../../art/branches_span.py) (lines 185–216) · git blob `0675aa70f44f895ce7392dc01fb42f5706ac1f64`
- **Mesh footprint (`branches_n_end.glb`)**: `26,564 B` · `432` triangles (`SpanEnds` `264` tris / 3 materials + `solid-colonly` `168` tris) · bounds `338.635 × 60.16 × 1.84 m`
- **Reuse & references**: `18` live instances across the 8-model family (`branches_n_end` ×6 on `branches_north`, `branches_s_end` ×6 on `branches_south`, `branches_crown_n/s` ×2, `branches_edge_e/w` ×2, `branches_roof_e/w` ×2); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_edges_current.jpg) · [measured drawing](study-branches_edges_drawing.svg)
- **Verdict**: `keep` (skewed `9.76°` bank-line landing slabs fit the river bank line with zero step, frame the twin `8 × 12 m` stair/lift shafts cleanly, and carry continuous `1.16 m` edge rails and flush `6 mm` brass walk guides)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Sectional connection**: At each of the 6 deck levels (`y = 0` to `y = 20.19 m` above the arch deck in `branches_north.tscn`), `branches_n_end` extends the `60.0 m` wide (`z = -30..+30 m`), `0.68 m` thick (`y = -0.68..0.00 m`) solid stone crossing deck outward from `|x| = 144.0 m` to the skewed `9.76°` bank line (`x = origin - cx + (-side * 84.6 + t*(cz + z + 5310.527)) / c`, roughly `|x| ≈ 160..170 m`) so the gallery floor meets the bank estate landings with a **`0.00 m` vertical step**.
- **Stair & lift cutouts**: Between `|x| = 147.0..155.0 m`, the slab opens two clean `8.0 × 12.0 m` vertical wells (`z = -18..-6 m` and `z = +6..+18 m`) for the paired `branches_stair` / `branches_estate_shaft` cores while keeping a full **`12.0 m` clear central through-walk** (`z = -6..+6 m`, framed by `6 mm`-high brass guide strips at `z = ±2.95 m`) and `12.0 m` clear outer wings (`|z| = 18..30 m`).
- **Next-level visibility at eye height**: Standing at `1.65 m` eye height on the `12.0 m` central through-walk looking outward along `±X` or into the `8 × 12 m` stair cutouts, the `1.16 m` green-and-brass deck edge balustrade (`y = 0..1.16 m`) sits cleanly `0.49 m` below eye level, giving uninterrupted sightlines across the skewed bank threshold to the multi-storey bank galleries and through the open stair well to the deck above (`+3.92 m` / `+4.03 m` storey pitch).

## One thing worth keeping

- **Exact skewed bank-line joinery with flush brass wayfinding**: Computing each polygonal slab edge directly against the river's `9.76°` bank chord (`art/branches_span.py:190-201`) eliminates jagged rectangular overlap seams between the straight river bridge and angled bank blocks, while `1.16 m` guarded edges and `6 mm` flush brass floor strips guide walkers cleanly past the twin stair wells across all 18 family instances.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), walk along the central through-walk (`z = 0`) past `|x| = 144..170 m` at `1.65 m` eye height to confirm zero step onto the bank gallery landing, unobstructed sightlines over the `1.16 m` green-and-brass parapet, and clean openings around both `8 × 12 m` stair wells.

## Missing evidence

- No live Godot in-engine screenshot of `branches_north` or the companion `branches_edge_e/w` / `branches_crown_n/s` models was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_n_end.glb`, `art/branches_span.py`, and `mods/base/blocks/branches_north.tscn`.
