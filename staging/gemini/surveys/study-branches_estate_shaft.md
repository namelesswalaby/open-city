# Reserve Survey — `study-branches_estate_shaft`

- **Work key**: `study-branches_estate_shaft` (Reserve index row 59)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `Up1WestShaft` (`transform = Transform3D(-1,0,0,0,1,0,0,0,-1,-58,0.000,-4.5)`)
- **Model & source**: `mods/base/models/branches_estate_shaft.glb` · [`art/branches_span.py`](../../art/branches_span.py) (`shaft()`, lines 276–299) · git blob `0675aa70f44f895ce7392dc01fb42f5706ac1f64`
- **Mesh footprint**: `44,108 B` · `732` triangles (`EstateShaft` `480` tris / 5 materials + `solid-colonly` `252` tris) · bounds `3.00 × 3.06 × 31.16 m`
- **Reuse & references**: `8` live instances (`4` in `branches_north.tscn`, `4` in `branches_south.tscn`), paired with animated `branches_car` & `branches_leaf` lift parts; zero GDScript node-name references.
- **Proofs**: [current view](study-branches_estate_shaft_current.jpg) · [measured drawing](study-branches_estate_shaft_drawing.svg)
- **Verdict**: `keep` (exact `3.0 × 3.0 m` shaft fit in `branches_walk`, clean dual-side `1.20 × 2.10 m` portals, brass vertical floor indexing)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Connection in section (`branches_north.tscn` · `Up1WestShaft`)**: Anchored at `(-58, 0, -4.5)`, the `3.00 × 3.00 m` vertical lift shaft drops cleanly through the dedicated `3.0 × 3.0 m` cutout in `branches_walk` (`x = -59.5..-56.5, z = -6..-3`) and rises six stacked bridge storeys (`30.48 m`, exact `5.08 m` pitch, `-0.68..0.00` base slab). At ground level (`y = 0.00`), the shaft opens onto the public gallery via a **`1.20 m` wide × `2.10 m` tall** walnut-and-green framed portal (`x = -0.60..+0.60, z = -1.50`) lit by a recessed `1.18 m` lamp strip (`y = 2.35`), while the opposite `+z` face opens directly into all six private `branches_c` / `branches_c_east` estate foyers (`y = i × 5.08 m`, `i = 0..5`) with `1.60 m` clear internal car width behind the jambs.
- **Next level visibility at eye height (`1.65 m`)**: Because the shaft is an enclosed private lift core, vertical continuity between storeys is communicated externally by the crisp brass frame collars (`y = i × 5.08 + 0.20..3.17 m`) repeating at every `5.08 m` deck along the green-and-walnut face (`study-branches_estate_shaft_current.jpg`, left panel), while at `1.65 m` eye height inside the open `1.20 × 2.10 m` ground portal (right panel) the opposite foyer opening and interior wall finish read cleanly.

## One thing worth keeping

- **Exact `1.60 m` internal car clearance & dual-face residential security (`art/branches_span.py:276-299`)**: Keeping the public promenade doorway strictly at Level 1 (`-z` closed above `y = 2.10 m`) while opening all six stacked `+z` doorways directly into private estate foyers solves private vertical access cleanly within the `3.0 × 3.0 m` structural cutout across all `8` live shafts.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), walk west along `Walk1` to `Up1WestShaft` `(-58, 0, -4.5)` at `1.65 m` eye height, verify flush `y = 0.00` entry into the `1.20 × 2.10 m` portal, confirm zero gap around the `3.0 × 3.0 m` `branches_walk` slab cutout, and verify the private lift car (`branches_car`) clears all six `+z` foyer doorways cleanly.

## Missing evidence

- No live Godot in-engine screenshot of `branches_north` with `branches_car` / `branches_leaf` operating inside `Up1WestShaft` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_estate_shaft.glb`, `art/branches_span.py`, and `mods/base/blocks/branches_north.tscn`.
