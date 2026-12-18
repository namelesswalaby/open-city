# Reserve Survey — `study-mrmc_shed_vault`

- **Work key**: `study-mrmc_shed_vault` (Reserve index row 73)
- **Live anchor verified**: cell `-68,1` · block `base:mrmc_g2` (`region.json` turn `0`) · scene [`mods/base/blocks/mrmc_g2.tscn`](../../mods/base/blocks/mrmc_g2.tscn) · node `ShedVault1` (`transform = Transform3D(1.0, 0, 0.0, 0, 1, 0, -0.0, 0, 1.0, 0.0, 0.0, 35.0)`)
- **Model & source**: `mods/base/models/mrmc_shed_vault.glb` · [`art/mrmc.py`](../../art/mrmc.py) (lines 211–232) · git blob `f302daabae7014010f89d2aba9dbc0426c79bac4`
- **Mesh footprint**: `134,356 B` · `2,364` triangles (`mrmc_shed_vault` `2,208` tris / 13 materials + `solid-colonly` `156` tris covering the `90 × 70 × 9 m` box and all three `30 m`-span barrel vaults) · bounds `90.18 × 71.025 × 15.30 m`
- **Reuse & references**: `4` live instances across `mrmc_g2`, `mrmc_g3`, `mrmc_h2`, `mrmc_h3`; built by `tools/make_mrmc.py:61`; zero GDScript node-name references.
- **Proofs**: [current view](study-mrmc_shed_vault_current.jpg) · [measured drawing](study-mrmc_shed_vault_drawing.svg)
- **Verdict**: `keep` (distinctive `90 × 70 m` triple barrel-vault roofline to `15.30 m`, crisp vertical cladding rhythm, centered `(M)` badge, and flush `y = 0.00` ground contact at walls, roller doors, bollards, and staff door)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs. path edge**: Approaching from the south road (`+Z`, `study-mrmc_shed_vault_current.jpg` left panel), `mrmc_shed_vault` reads immediately as a three-aisle vaulted industrial shed: three `30.0 m`-span curved barrel vaults spring from the `9.00 m` eaves to `15.00 m` crown (`15.30 m` across crown ridge rooflights), cleanly differentiating MRMC's east wing (`g2..h3`) from the west wing's sawtooth sheds (`b2..d3`). Along the front path edge (`z = 0.00`, right panel), vertical cladding ribs, a continuous `1.00 m`-tall clerestory glass strip at `y = 5.10..6.10 m`, MRMC's navy/amber frieze (`y = 6.95..9.00 m`) with centered `(M)` roundel, two `6.0 × 5.0 m` closed roller doors (`x = ±30.0 m`) guarded by yellow bollards, and a central `1.20 × 2.20 m` glazed staff door read cleanly at `1.65 m` eye height.
- **Measured ground contact**: The main wall box (`y = 0.00..9.00 m`), both `6.0 × 5.0 m` roller-door bases, all four yellow corner bollards, and the central `1.20 × 2.20 m` staff door meet the tarmac apron flush at exact **`y = 0.00`** with zero float, undercut, or coplanar flicker. On `mrmc_g2` (`z = +35.0`), the `70.0 m` depth leaves **`15.0 m` clear frontage south** of the front face (`z = +35..+50`).

## One thing worth keeping

- **Distinctive triple-vault skyline paired with crisp frontage**: Extruding three smooth `30 m`-span curved vaults (`+6.0 m` rise) crowned by long skylights over a unified ribbed-and-banded industrial wall gives MRMC's east quadrant a memorable architectural silhouette at `2,364` triangles.

## Matching in-game check (Godot)

- Teleport to cell `-68,1` (`mrmc_g2`), approach `ShedVault1` (`z = +35`) from the south road at `1.65 m` eye height to confirm the triple barrel-vault profile, centered `(M)` badge, grounded roller-door bollards, and flush `y = 0.00` base line across the `90 m` facade.

## Missing evidence

- No live Godot in-engine screenshot of `mrmc_g2` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/mrmc_shed_vault.glb`, `art/mrmc.py`, and `mods/base/blocks/mrmc_g2.tscn`.
