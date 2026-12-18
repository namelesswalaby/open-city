# Reserve Survey — `study-branches_shops`

- **Work key**: `study-branches_shops` (Reserve index row 101)
- **Live anchor verified**: cell `67,-51` · block `base:branches_e2` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_e2.tscn`](../../mods/base/blocks/branches_e2.tscn) · node `Services` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 49.59, -90)`)
- **Model & source**: `mods/base/models/branches_shops.glb` · [`art/branches_banks.py`](../../art/branches_banks.py) (lines 13–99, `link(school=False, south=False, west=False)`) · git blob `e13fa8499d8b3bbef2597e81b7fe9c052bda36b3`
- **Mesh footprint**: `480,904 B` · `8,724` triangles (`LocalShops` `8,052` tris / 12 materials + `solid-colonly` `672` tris covering floor slab, soffit, four bearing walls, and four walk-in shop shells) · bounds `169.20 × 60.10 × 20.32 m`
- **Reuse & references**: `1` live instance (`branches_e2.tscn`, north-crossing east-bank counterpart to `branches_s_shops`/`branches_w_shops` surveyed at row 97); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_shops_current.jpg) · [measured drawing](study-branches_shops_drawing.svg)
- **Verdict**: `keep` (identical clean `8.0 × 3.8 m` indoor retail arcade module as row 97, aligned cleanly to the north river crossing with `6.34 m` skewed bank portals and four walk-in `CAFE`/`GROCER` shells)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Sectional connection**: Mounted at `y = 49.59 m` world (`z = -90 m`) spanning between East 1 and East 2, `branches_shops` carries the four bearing walls (`x = ±84, ±65 m`) down `-15.24 m` to the track floor beneath while cutting **`6.34 m`-wide skewed bridge openings** (`9.76°` aligned with `branches_north`) cleanly through the west river-side bearing walls. Inside, the **`8.00 m`-wide × `3.80 m`-high central arcade** (`z = -4..+4 m`, crossed by an `8.00 m` north–south walk `x = -4..+4 m`) links the `5.0 m` outer end galleries (`|x| = 57.5..62.5 m`) and four `49 × 21 m` glazed retail shells (`CAFE` on `+Z`, `GROCER` on `-Z`), each with a `4.00 × 2.85 m` open doorway over a flush `12 mm` brass sill.
- **Next-level visibility at eye height**: Standing at `1.65 m` eye height inside the illuminated `3.80 m` arcade (`study-branches_shops_current.jpg` left panel), sightlines run straight past the `y = 0.68..2.85 m` shopfront glazing through the `6.34 m` skewed crossing portals toward `branches_north` and the stepped upper residential galleries (`+5.08 m` above) visible beyond the `60 m` span.

## One thing worth keeping

- **Consistent East-bank retail link alignment**: Preserving the exact `8.0 m` mall geometry, `4.0 × 2.85 m` walk-in doors, recessed `4 m` soffit lighting, and custom `9.76°` skewed north-bridge cutout gives East 2 effortless continuity between its residential bays and the north crossing.

## Matching in-game check (Godot)

- Teleport to cell `67,-51` (`branches_e2`), walk onto `Services` (`y = 49.59 m, z = -90`) along the `8.0 m` retail arcade at `1.65 m` eye height to confirm flush `0.00 m` floor transitions, legible `CAFE`/`GROCER` signs, and clear passage through the `6.34 m` west river-bridge opening.

## Missing evidence

- No live Godot in-engine screenshot of `branches_e2` combining `Services` with `branches_north` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_shops.glb`, `art/branches_banks.py`, and `mods/base/blocks/branches_e2.tscn`.
