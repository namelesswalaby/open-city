# Reserve Survey — `study-stone_privy`

- **Work key**: `study-stone_privy` (Reserve index row 40)
- **Live anchor verified**: cell `70,54` · block `base:stone_row` (`region.json` turn `2`) · scene [`mods/base/blocks/stone_row.tscn`](../../mods/base/blocks/stone_row.tscn) · node `Shed1` (`transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -35.4, 0, -19.9)`)
- **Model & source**: `mods/base/models/stone_privy.glb` · [`art/stone_row.py`](../../art/stone_row.py) · git blob `b7535482652b23f5adfa14daeb88f4e0ad84524e`
- **Mesh footprint**: `13,448 B` · `180` triangles (`stone_privy` `120` tris / 4 materials + `solid-colonly` `60` tris) · bounds `2.70 × 2.115 × 2.289 m` (W × D × H incl. roof eaves)
- **Reuse & references**: `12` live instances in `mods/base/blocks/stone_row.tscn` (one at the bottom of every cottage back yard); built by `tools/make_stone_row.py:138`; zero GDScript node-name references.
- **Proofs**: [current view](study-stone_privy_current.jpg) · [measured drawing](study-stone_privy_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated geometry defect in the side-wall/roof junction across all 12 yards)

## Direct answer to the Reserve question

> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Operating point**: Each `stone_privy` stands at the bottom of a `6.0 m`-wide walled back yard (`Shed1` at `(-35.4, 0, -19.9)` turned `180°` so its front wall faces into the yard). Its operating face is the `2.40 m`-wide front wall (`z = 0.00`) holding twin shut plank doors (`0.75 × 1.80 m` each, iron latches at `y = 0.95 m`, left coal house and right privy).
- **Tightest clearance at human height**: Standing on the yard side before either door, lateral clearance is the full `2.40 m` bay width (`~5.6 m` between yard walls), and the tightest vertical clearance is the lean-to front slate eave overhang (`z = +0.25`) whose underside sits at **`y = 2.21 m`** (`+0.46 m` headroom over a `1.75 m` person, `+0.56 m` over `1.65 m` eye height). All walls and doors rest squarely on `y = 0.00`.

## Demonstrated problem (one thing to fix)

- **Open `0.305 m` triangular gap above both stone side walls (`art/stone_row.py:145-146`)**: The front wall rises to `PRIVY_FRONT_H = 2.20 m` and the rear wall to `PRIVY_BACK_H = 1.80 m`, covered by a sloped mono-pitch slate roof (`y = 2.25` at `z = +0.25` falling to `y = 1.85` at `z = -1.85`, thickness `0.08 m`). However, both `0.30 m`-thick outer side walls (`x = ±1.05`, `z = -1.30..-0.30`) and the `0.15 m` internal partition stop flat at **`y = 1.80 m`** instead of raking up to the roof plane. At the front end of each side wall (`z = -0.30`), the roof underside is at `y = 2.105 m`, leaving a **`0.305 m` tall × `1.00 m` long open triangular wedge** on both flanks — visibly showing as a dark notch beneath the right roof overhang in `study-stone_privy_current.jpg` (left panel).
- **Remedy (staged design note only)**: Replace the flat side-wall boxes (`art/stone_row.py:145-146`) with raked side slabs whose `top_y` tracks the lean-to underside (`2.11 m` at `z = -0.30` down to `1.80 m` at `z = -1.30`) so the coal house and privy close weather-tight under the slate roof on all 12 yards.

## Matching in-game check (Godot)

- Teleport to cell `70,54` (`stone_row`), walk behind the cottages into the first back yard (`Shed1`), and inspect the side wall below the slate roof eave at `1.65 m` eye height from a `45°` front-corner angle; confirm the `0.305 m` wedge gap is visible along both side walls and that the doors/walls sit flush on the yard flags.

## Missing evidence

- No live Godot in-engine screenshot of `stone_row` back yards has been captured in this pass; the visual check uses a headless Blender 5.3.0 EEVEE render of `mods/base/models/stone_privy.glb` verified against `art/stone_row.py` and `mods/base/blocks/stone_row.tscn`.
