# Study: `kit_garage_clear` — Full-clearance garage (`oxgate_edge_s1`)

- **Reserve key:** `study-kit_garage_clear` (`staging/gemini/reserve.csv` row 28)
- **Site verified in `mods/base/maps/region.json`:** cell `(-65, 85)` → `base:oxgate_edge_s1` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_edge_s1.tscn` · node `Buildings/Garage` · `Transform3D(-0.06976, 0, 0.99756, 0, 1, 0, -0.99756, 0, -0.06976, -10.0, 0, 16.0)` (rotated `+94°` so local `+Z` drive-in bay opens East onto the `64.0 × 78.0 m` gravel `Yard`)
- **Source blob:** `0d9c1b4f69f151c6abef8507a86bf18d84699d6e` (`art/kit_garage_clear.py`)
- **Built asset:** `mods/base/models/kit_garage_clear.glb` (`138,172 B`, `2,376` tris: `kit_garage_clear` `2,016` tris / 12 surfaces, `solid-colonly` `360` tris / 1 surface; bbox `5.62 × 8.53 × 5.05 m`)
- **Reuse:** `1` live instance (`oxgate_edge_s1.tscn`); `0` runtime `.gd` references; `1` layout generator reference (`tools/make_oxgate_edge.py:78`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_garage_clear_current.jpg](study-kit_garage_clear_current.jpg) · [study-kit_garage_clear_drawing.svg](study-kit_garage_clear_drawing.svg)

## Question

> Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance.

## Measured findings

1. **Vehicle sweep & Borg 220 clearance on `oxgate_edge_s1`:**
   - Facing East (`+94°`) at `(-10.0, 0, 16.0)`, the garage looks straight across `52 m` of open gravel `Yard` (`x = -22.0..+42.0, z = -38.0..+40.0`) with zero obstacles ahead, allowing a straight approach onto the sloped `3.44 × 0.55 m` front concrete apron (`y = 0.01..0.08 m`).
   - **Front drive-in doorway (`local z = +3.80`):** **`3.04 m` wide × `2.40 m` tall** (`FLOOR_Y = 0.08 m`). A centred Borg 220 (`1.98 × 5.90 m` physics box, `2.22 m` body / `2.73 m` mirrors / `6.27 m` visible length, `1.90 m` cab height) passes cleanly with **`+0.155 m`/side** spare past its mirrors (`+0.53 m`/side physics) and **`+0.50 m`** headroom under the door header (`+0.68 m` under the stowed sectional overhead door at `y = 2.66 m`).
   - **Clear interior parking bay (`4.58 × 6.76 m` ahead of the shallow `0.52 m` rear workbench at `z = -3.64..-3.12`):** centred at `z = +0.26 m`, the Borg 220 clears both the rear workbench and the inside front threshold by **`+0.245 m`** visible (`+0.43 m` physics).
   - **Tightest vehicle-exit clearance:** driver and passenger exit probes (`x = ±1.90 m`, `r = 0.35 m` → outer edge `±2.25 m`) clear both interior side walls (`±2.29 m`) by **`+0.04 m` (`4 cm`)** on each side — solving the `-35 cm` exit-probe clash found on the older compact `kit_garage` (`study-kit_garage`).

2. **Nearest pedestrian crossing & walk-out path:**
   - Stepping out the driver side (`local x = -1.90 m`) leads directly to the open **west side personnel door** (`local x = -2.45, z = +1.45`, **`1.04 × 2.12 m`** clear — facing due North on `oxgate_edge_s1` straight toward `Office` at `(-8.0, 0, -12.0)`!). The swung-in `door` leaf (`0.05 × 2.08 × 0.92 m`) is folded flat against the interior west wall at `z = +1.99..+2.91 m`, completely outside the vehicle bay and exit probes.

3. **Ground contact & visual inspection:**
   - Concrete foundation slab extends `-0.40 m` below grade to `+0.08 m`, front apron embeds `-0.12 m` below grade, all five game-painted roles (`siding`, `siding_line`, `roof`, `trim`, `door`) are present with siding shadow lines cleanly broken at all openings.
   - Visual inspection of [study-kit_garage_clear_current.jpg](study-kit_garage_clear_current.jpg) (rendered with `borg_220.glb` parked inside at `z = +0.26`) confirms crisp mirror and roof clearances, stowed overhead door well above the cab, open side door leaf tucked flat, grounded gooseneck lamp, and zero clipping.

## One thing worth keeping

Keep `kit_garage_clear` as the reference full-size pickup garage: it fits a Borg 220 completely behind the threshold with `+15.5 cm`/side at the mirrors, `+24.5 cm` at each end, `+4 cm` on both `±1.90 m` exit probes, and a folded-flat side door leaf opening cleanly toward `Office` on `oxgate_edge_s1`.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-65, 85)` (`oxgate_edge_s1`) at noon and rain-21; drive a Borg 220 straight west off `Yard` through the `3.04 × 2.40 m` bay door until fully inside (`local z = +0.26`), step out both driver and passenger doors to verify the `+4 cm` exit-probe clearance works without snapping outside, and walk north out the `1.04 × 2.12 m` side door toward `Office`.
2. Verify game recolouring swaps `siding`/`siding_line`/`roof`/`trim`/`door` cleanly while keeping the sloped apron seated flush on `Yard`.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive Borg 220 drive-in/exit-probe play check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_garage_clear.glb` with `borg_220.glb`).
- No surrounding `oxgate_edge_s1` gravel `Yard`, `Office`, or west tree scatter rendered in the isolated Blender proof.
