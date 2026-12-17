# Row 13 · `kit_shoe_outlet` (Anchor · `oxgate_strip_8e`)

- **Cell · scene · child**: `-64,83` · `mods/base/blocks/oxgate_strip_8e.tscn` · `Buildings/Anchor`
- **Scene transform**: `Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, 28.0, 0, -21.0)` (local `+Z` broad display windows face West toward Elm Street)
- **Source**: `art/kit_shoe_outlet.py` (git blob `9af6fc00acca4cf2e55e522bbd8ec133ec5d8e18`)
- **Reuse count & every use**: **3 live instances** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_4e.tscn` (`1`), `7w` (`1`), `8e` (`1`)
  - `tools/make_oxgate_crossroads.py:35` (`"shoe outlet": ("kit_shoe_outlet", 30.0, 20.0, 7.8)`)
- **Metrics (live untouched GLB)**: `1,776` tris (`1,212` seen across `24` surfaces + `564` `solid-colonly`), `110,700` bytes, bbox `30.10 × 20.75 × 7.75 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured section/plan drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, broad display windows `h = 1.25 m` + public entry straight-through view `h = 1.65 m`): [13-kit_shoe_outlet_current.jpg](13-kit_shoe_outlet_current.jpg)
- Measured floor plan & seated-shopper vs display-rack section drawing: [13-kit_shoe_outlet_drawing.svg](13-kit_shoe_outlet_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Show the height of one display against a seated shopper. Trace the 2.20 × 2.35 public and 1.60 × 2.25 stock doors separately.*

- **What already works**: The `30.00 × 20.00 m` outlet cleanly separates customer circulation (central `4.20 m` wood promenade -> 6 shoe-box racks, 4 padded fitting benches, front-West checkout) from the rear stock room (`z = -10.0..-5.4`).
  - **Door dimensions audit**: Front public double door on `+Z` is **`2.40 × 2.45 m`** (slightly wider/taller than `2.20 × 2.35 m`), interior stock-room partition double door (`z = -5.40`) is exact **`2.20 × 2.35 m`**, and rear alley stock delivery door (`-Z`) is exact **`1.60 × 2.25 m`**.
  - **Display height vs seated shopper**: Each display rack stands `1.64 m` high (`y = 1.70 m` top above grade) across a `1.60 m` clear aisle from the `0.55 m`-high padded fitting bench (`FLOOR_Y + 0.49 m`), placing a seated Windows 407 shopper's eye (`~1.18 m`) right across the middle/upper shoe-box tiers (`0.40 m` below the rack top).
- **Human contact point (`1.75 m` standing / `1.18 m` seated eye)**: The front `2.40 × 2.45 m` public doorway has bare stucco jambs (no vertical `bronze` door frame or brushed-`aluminum` pull/push hardware), and the `0.70 m` teal entry canopy lacks recessed soffit downlights to separate the public entry from the flanking `11.20 m` display glass in rain.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Frame the front `2.40 × 2.45 m` public doorway in full-depth `bronze` jambs + `aluminum` pull/push bars, add a flush walk-off mat, and set 3 recessed `lamp_shop` soffit discs beneath the teal entry eyebrow.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_8e`, noon & rainy `21:00`), GPU ms across 3 instances, and interactive fitting-bench seat contact check with `human_rig`.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single bronze public-entry jamb/hardware & eyebrow-downlight pass (`3` live instances).
