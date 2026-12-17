# Study: `kit_yard_sale` — Cul-de-sac Saturday yard sale (`oxgate_edge_e3`)

- **Reserve key:** `study-kit_yard_sale` (`staging/gemini/reserve.csv` row 33)
- **Site verified in `mods/base/maps/region.json`:** cell `(-59, 78)` → `base:oxgate_edge_e3` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_edge_e3.tscn` · node `Buildings/YardSale` · `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -26.0, 0, -8.0)` (front tables, bicycle, and blank `sign_panel` face due South `+Z` toward the `55.0 × 7.0 m` asphalt cul-de-sac `Stub`)
- **Source blob:** `0e187cd5d86532c2bd99bc02f9a8da1b5235a762` (`art/kit_yard_sale.py`)
- **Built asset:** `mods/base/models/kit_yard_sale.glb` (`30,116 B`, `400` tris, `1` seen part `kit_yard_sale` / 13 surfaces, `0` collider; bbox `3.98 × 2.42 × 1.54 m`)
- **Reuse:** `1` live instance (`oxgate_edge_e3.tscn`); `0` runtime `.gd` references; `1` layout generator reference (`tools/make_oxgate_edge.py:84`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_yard_sale_current.jpg](study-kit_yard_sale_current.jpg) · [study-kit_yard_sale_drawing.svg](study-kit_yard_sale_drawing.svg)

## Question

> Locate the public approach or operating point and measure its tightest clearance at human height.

## Measured findings

1. **Public approach on `oxgate_edge_e3`:**
   - Placed at `(-26.0, 0, -8.0)` facing due South (`+Z`), `YardSale` sits on the front lawn of `RanchNorth` (`-20.0, 0, -24.0`), `4.5 m` north of the `7.0 m`-wide asphalt cul-de-sac `Stub` (`z = -3.5..+3.5`) and `10.0 m` west of `DriveNorth` (`-14.0, 0, -9.0`).
   - Coming east down the cul-de-sac, the staked cardboard `sign_panel` (`0.68 × 0.48 m` at `local x = +1.62, z = +1.02`), red-framed upright bicycle (`z = +0.76`), two white folding tables loaded with moving boxes and a flared-shade ceramic lamp (`y = 0.73 m`), and the colourful 3-coat clothes rack behind (`y = 1.52 m`) form an immediate Saturday-morning residential vignette.

2. **Operating point & tightest clearance at human height (`1.65 m` eye / `1.75 m` tall):**
   - **Front browsing approach (`+Z`):** a **`0.86 m` clear opening** between the bicycle's front tyre (`x = +0.66`) and the staked yard-sale sign's west edge (`x = +1.28`) leads into the browsing space in front of both `0.73 m`-high folding tables.
   - **Tightest visual aisle between props:** **`0.68 m`** between the upright bicycle (`z = +0.76`) and the west table's front lip (`z = +0.02`), `0.58 m` between the east table back (`z = -0.62`) and the clothes rack (`z = -1.22`), and `0.42 m` between the two tables (`x = -0.26 .. +0.16`). Because `kit_yard_sale` has **`0` collider** (non-blocking street-dressing vignette), pedestrians can walk cleanly right up to the tables without snagging on tight gaps.

3. **Ground contact & visual inspection:**
   - All eight steel table legs (`y = 0.00..0.68 m`), the front-west moving box (`y = 0.00..0.36 m`), the clothes-rack base rail (`y = 0.00..0.06 m`), the wooden sign stake (`y = 0.00..1.00 m`), and both hexagonal bicycle tyres (`flat bottom r·cos 30° = 0.26 m` → centre `y = 0.26 m` resting flush at `y = 0.00 m`) touch grade cleanly.
   - Visual inspection of [study-kit_yard_sale_current.jpg](study-kit_yard_sale_current.jpg) confirms zero floating parts, crisp silhouette readability for every prop within the exact `400`-triangle budget, and an unobstructed blank `sign_panel`.

## One thing worth keeping

Keep `kit_yard_sale` unchanged: it packs two grounded folding tables, four boxes, a shaded table lamp, a 3-coat clothes rack, an upright bicycle, and a staked `sign_panel` into an exact `400`-triangle single-part vignette with zero collider snags.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-59, 78)` (`oxgate_edge_e3`) at noon; walk east along the cul-de-sac `Stub` past `YardSale` (`-26, 0, -8`) to confirm the staked cardboard `sign_panel`, red bicycle, and clothes rack read cleanly against `RanchNorth` and rest flush on `land_ground`.
2. Confirm `0` collision snagging when walking closely around the front tables and bicycle.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive walk-around check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_yard_sale.glb`).
- No surrounding `oxgate_edge_e3` cul-de-sac `Stub`, `RanchNorth`, or turf slope rendered in the isolated Blender proof.
