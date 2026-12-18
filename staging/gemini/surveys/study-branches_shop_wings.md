# Reserve Survey — `study-branches_shop_wings`

- **Work key**: `study-branches_shop_wings` (Reserve index row 97)
- **Live anchor verified**: cell `68,-48` · block `base:branches_e4` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_e4.tscn`](../../mods/base/blocks/branches_e4.tscn) · node `Services` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 49.59, -90)`)
- **Model family & source**: 2-model local retail wing family (`branches_s_shops` on `branches_e4`, `branches_w_shops` on `branches_w4`; primary surveyed: `mods/base/models/branches_s_shops.glb`) · [`art/branches_banks.py`](../../art/branches_banks.py) (lines 13–99) · git blob `e13fa8499d8b3bbef2597e81b7fe9c052bda36b3`
- **Mesh footprint (`branches_s_shops.glb`)**: `480,904 B` · `8,724` triangles (`LocalShops` `8,052` tris / 12 materials + `solid-colonly` `672` tris covering floor slab, ceiling soffit, bearing walls, and glazed shopfronts with `4.0 m` open doorways) · bounds `169.20 × 60.10 × 20.32 m`
- **Reuse & references**: `2` live instances (`branches_e4.tscn`, `branches_w4.tscn`); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_shop_wings_current.jpg) · [measured drawing](study-branches_shop_wings_drawing.svg)
- **Verdict**: `keep` (spacious `8.0 m`-wide indoor neighbourhood retail arcade framing glazed `CAFE` and `GROCER` shopfronts with `4.0 × 2.85 m` open portals, `6.34 m` skewed crossing openings, and clean recessed strip lighting)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Sectional connection**: Mounted at `y = 49.59 m` world (`z = -90 m`) spanning the `60.0 m` space between two residential bank bays (`x = -84.6..+84.6 m`), `branches_s_shops` continues the four structural bearing walls (`x = ±84, ±65 m`) down `-15.24 m` to the track deck beneath while carving **`6.34 m`-wide skewed crossing openings** (`v - 3.17..v + 3.17`, `9.76°` aligned with the south river bridge) straight through the river-side bearing walls. Inside, an `8.00 m`-wide central arcade (`z = -4.0..+4.0 m`, clear height `H = 3.80 m`, crossed by an `8.00 m` north–south cross-walk `x = -4.0..+4.0 m`) links two `5.0 m`-wide outer end galleries (`|x| = 57.5..62.5 m`) and four walk-in shop shells (`49.0 × 21.0 m` each, walnut `CAFE` on `+Z`, green `GROCER` on `-Z`), each entered through an unobstructed **`4.00 × 2.85 m` open doorway** (`0.012 m` brass threshold).
- **Next-level visibility at eye height**: Standing at `1.65 m` eye height inside the `3.80 m`-tall covered arcade (`study-branches_shop_wings_current.jpg` left panel), the horizontal sightline runs cleanly `120+ m` down the `8.0 m` mall past `CAFE` and `GROCER` display glazing (`y = 0.68..2.85 m`, brass sill at `0.68 m`) out through the `6.34 m` skewed bank portal toward the open river bridge and upper stepped galleries (`+5.08 m` above) visible beyond the `60 m` arcade overhang.

## One thing worth keeping

- **Generous daylight-to-arcade civic retail street**: Pairing a wide `8.0 × 3.8 m` through-arcade, distinct walnut (`CAFE`) and green (`GROCER`) shopfront trim with brass sills and `4.0 × 2.85 m` walk-in portals, and `6.34 m` bank-skewed bridge openings turns the link between residential bays into an inviting neighbourhood high street.

## Matching in-game check (Godot)

- Teleport to cell `68,-48` (`branches_e4`), walk onto the garden deck (`y = 49.59 m, z = -90`) through the `8.0 m` shop arcade at `1.65 m` eye height to confirm the `CAFE` and `GROCER` signage (`y = 3.32 m`), `4.0 × 2.85 m` open doorways, flush brass thresholds, and clear `6.34 m` skewed crossing portal.

## Missing evidence

- No live Godot in-engine screenshot of `branches_e4` (showing `branches_s_shops` joined to the south crossing and adjacent residential courts) was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_s_shops.glb`, `art/branches_banks.py`, and `mods/base/blocks/branches_e4.tscn`.
