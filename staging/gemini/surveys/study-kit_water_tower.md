# Study: `kit_water_tower` — Municipal steel water tower (`oxgate_mall_d4`)

- **Reserve key:** `study-kit_water_tower` (`staging/gemini/reserve.csv` row 32)
- **Site verified in `mods/base/maps/region.json`:** cell `(-60, 84)` → `base:oxgate_mall_d4` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_mall_d4.tscn` · node `Buildings/WaterTower` · `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 15.0, 0, 15.0)` (southeast lawn corner of the Mall superblock; valve house steel door faces due South `+Z`)
- **Source blob:** `6b536e11f4f7793bd264e8d72596442d17c3b8fe` (`art/kit_water_tower.py`)
- **Built asset:** `mods/base/models/kit_water_tower.glb` (`229,036 B`, `4,104` tris: `kit_water_tower` `3,342` tris / 9 surfaces, `solid-colonly` `762` tris / 1 surface; bbox `10.46 × 11.85 × 29.39 m`)
- **Reuse:** `1` live instance (`oxgate_mall_d4.tscn`); `0` runtime `.gd` references; `2` layout/plan references (`tools/make_oxgate_hospital.py:94`, `tools/plan_oxgate_crossroads.py:32`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_water_tower_current.jpg](study-kit_water_tower_current.jpg) · [study-kit_water_tower_drawing.svg](study-kit_water_tower_drawing.svg)

## Question

> Compare the road silhouette with the path edge and measure one point of contact with the ground.

## Measured findings

1. **Road silhouette vs. path edge on `oxgate_mall_d4`:**
   - Rising **`29.39 m`** to its red aviation beacon above the southeast corner of Oxgate Mall at `(15.0, 0, 15.0)`, the tower is Oxgate's primary south-edge sky landmark — clearly legible from cells away (including across the road in `oxgate_edge_s5`, directly above `Ditch` and `FieldGate`). Its pale sky-blue `8.50 m`-diameter drum with blank municipal navy band (`y = 20.75..22.05 m`), wrap-around catwalk guardrail (`y = 18.30 m`), conical roof, central frost-proof riser, and six battered X-braced legs form an unmistakable open steel silhouette.
   - **Path-edge relationship:** `WaterTower` sits well back on the open southeast grass lawn (`z = 0..39, x = -49..39`), **`26.0 m` north of `PavementSouth`** (`z = +41.0`), **`26.0 m` west of `PavementEast`** (`x = +41.0`), and **`15.0 m` south of `MallparkLot3` asphalt** (south edge `z = 0.0`). At ground level, a `2.75 m`-wide walkable clearance encircles the central `3.20 × 3.20 m` valve-house pad inside the `5.20 m`-radius hexagonal leg ring (`3.75 m` clear between adjacent concrete pier footings), and the climbing ladder along leg 0 begins safely `2.60 m` above grade.

2. **Measured point of contact with the ground:**
   - **Front-right concrete pier footing (Leg 0, `local x = +4.50, z = +2.60` → block `(19.50, 0.00, 17.60)`):** pyramidal poured-concrete pier tapering from **`1.45 × 1.45 m` at `y = -0.50 m` below grade** through **`1.29 × 1.29 m` at grade (`y = 0.00 m`)** to **`1.02 × 1.02 m` at `y = +0.85 m`**, topped by a `0.68 × 0.08 × 0.68 m` dark-steel anchor plate seating the `0.36 m` battered steel leg (`art/kit_water_tower.py:92-102`).
   - All six footings embed `-0.50 m` below grade and the central concrete valve-house pad embeds `-0.48 m` below grade (`y = -0.48 .. +0.04 m`), so sloped edge terrain can never expose an underside.
   - Visual inspection of [study-kit_water_tower_current.jpg](study-kit_water_tower_current.jpg) confirms clean X-brace intersections, grounded footings and valve house, recessed south steel door with handle, crisp catwalk rail, safety-offset ladder, and zero floating geometry or clipping.

## One thing worth keeping

Keep `kit_water_tower` unchanged: its `29.39 m` municipal silhouette, `-0.50 m` buried pyramidal concrete footings, grounded central valve house, crisp 3-tier X-bracing, and safety-offset leg-to-roof ladder read cleanly from highway distance down to arm's reach in `4,104` triangles.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-60, 84)` (`oxgate_mall_d4`) at noon and rain-21; view the tower from `PavementSouth` (`15, 0, 41`) and walk beneath the legs around the valve house (`15, 0, 15`) to confirm solid pier/riser/valve-house colliders and verify whether `oxgate_mall_d4.tscn`'s 14-tree `[-49..49]` scatter (`clear: []`) places any tree intersecting the tower's `5.20 m` leg ring.
2. Note for block metadata cleanup: `oxgate_mall_d4.tscn:79` tags `WaterTower` with `metadata/walk_in = true` even though its valve house door is a solid closed slab (not a walk-in interior).

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or live scatter-overlap check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_water_tower.glb`).
- No surrounding `oxgate_mall_d4` pavements, `MallparkLot3` parking bays, or 14-tree scatter rendered in the isolated Blender proof.
