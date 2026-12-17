# Study: `kit_florist_uniforms` — Dual-tenant florist & uniforms block (`oxgate_mainnorth_c1`)

- **Reserve key:** `study-kit_florist_uniforms` (`staging/gemini/reserve.csv` row 27)
- **Site verified in `mods/base/maps/region.json`:** cell `(-61, 79)` → `base:oxgate_mainnorth_c1` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_mainnorth_c1.tscn` · node `Buildings/Florist` · `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -25.0, 0, 10.0)` (both storefronts face due South `+Z` onto `DragparkLot1`)
- **Source blob:** `2bad3ecd251299393e59731dee5648148e150dae` (`art/kit_florist_uniforms.py`)
- **Built asset:** `mods/base/models/kit_florist_uniforms.glb` (`207,580 B`, `3,576` tris: `kit_florist_uniforms` `2,664` tris / 23 surfaces, `solid-colonly` `912` tris / 1 surface; bbox `30.14 × 22.13 × 5.79 m`)
- **Reuse:** `1` live instance (`oxgate_mainnorth_c1.tscn`); `0` runtime `.gd` references; `1` layout generator reference (`tools/make_oxgate_hospital.py:80`).
- **Status / verdict:** `survey-done`
- **Proof & drawing:** [study-kit_florist_uniforms_current.jpg](study-kit_florist_uniforms_current.jpg) · [study-kit_florist_uniforms_drawing.svg](study-kit_florist_uniforms_drawing.svg)

## Question

> Locate the public approach or operating point and measure its tightest clearance at human height.

## Measured findings

1. **Public approach on `oxgate_mainnorth_c1`:**
   - The `30.00 × 22.00 m` dual-tenant block sits at `(-25.0, 0, 10.0)` on the north edge of `DragparkLot1`, immediately west of seven tiled `kit_strip_mall_unit` bays (`Shops1`–`Shops7`). A solid interior party wall at `local x = 0.00` divides the building into two independent walk-in stores:
     - **West — Florist (`x = -15.0 .. 0.0`):** sage accent fascia, blank `12.80 × 0.88 m` `sign_panel`, central open front entrance at `local x = -7.50` (`block x = -32.50, z = +20.35`), display flower stands, West glass floral cooler, wooden wrapping counter, and rear exit at `x = -7.50, z = -11.00`.
     - **East — Uniforms (`x = 0.0 .. +15.0`):** navy accent fascia, blank `12.80 × 0.88 m` `sign_panel`, central open front entrance at `local x = +7.50` (`block x = -17.50, z = +20.35`), window garment stands, 4 parallel chrome racks, 2 East fitting booths, checkout counter, and rear exit at `x = +7.50, z = -11.00`.

2. **Tightest clearance at human height (`1.65 m` eye / `1.75 m` tall):**
   - **Front public entrances (`local x = ±7.50, z = +10.35`, recessed `0.65 m` under the flush front fascia):** `1.80 × 2.35 m` structural opening with two inward-swung `0.06 m`-thick `door` leaves (`x = ±7.50 ± 0.85`), leaving **`1.64 m` clear width × `2.35 m` height** (`0.06 m` slab step-up from grade; concrete foundation buried `-0.45 m`).
   - **Interior shopping aisles:** `3.20+ m` clear down the Florist centreline and `3.40 m` clear between the Uniform shop chrome rails (`CEIL_Y = 3.90 m`).
   - **Rear service doors (`local z = -11.00`):** `1.40 × 2.20 m` opening (`1.31 m` clear past the swung-in rear door leaf).
   - **Site sidewalk clearance in front of the building (`oxgate_mainnorth_c1.tscn`):** **`0.00 m`!** `Florist`'s front facade piers stand at `block z = 10.0 + 11.0 = +21.00`, while `Row1` (`kit_bay_row_single_12`, `5.40 m` stall depth) is centred at `(-24.4, 0, 23.7)`, placing its front stall line at exact **`z = 23.7 - 2.70 = +21.00`**.

## One demonstrated problem

**Unframed raw-brick doorway/transom cutouts in `kit_florist_uniforms` — compounded on `oxgate_mainnorth_c1` by zero sidewalk separation from `Row1` parking stalls:**

1. **Kit defect (`art/kit_florist_uniforms.py:101, 105, 118-123`, visible directly in panel 2 of [study-kit_florist_uniforms_current.jpg](study-kit_florist_uniforms_current.jpg)):** both `1.80 × 2.35 m` entrances and their `1.80 × 0.64 m` transoms are cut directly out of raw buff-terracotta brick with **zero aluminum/steel door jambs, threshold plates, or transom frame**. A thin `10 cm` horizontal slice of unsupported raw brick (`y = 2.41..2.51 m`) floats between the open doorway and the transom glass, while the flanking display windows DO carry dark vertical steel mullions and pale stone bulkheads that terminate abruptly against bare brick corners. Adding a continuous `mullion` door-and-transom frame around both entries (`+16` boxes, `0` new materials) will unify the storefront cleanly.
2. **Site pinch (`mods/base/blocks/oxgate_mainnorth_c1.tscn:63, 113, 131`):** because `Row1`'s parking bay nose (`z = +21.00`) touches `Florist`'s front piers (`z = +21.00`) with `0.00 m` sidewalk, `Car1` (`base:pickup` at `(-33.85, 0.3, 23.7)`) and any Borg 220 (`6.27 m` long vs `5.40 m` bay) overhang `0.43 m` north into `z = +20.57`, encroaching into the `0.65 m` recessed doorway soffit directly outside the Florist entrance (`x = -32.50`).

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-61, 79)` (`oxgate_mainnorth_c1`) at noon and rain-21; stand in front of `Car1` (`-33.85, 0, 23.7`) and walk east across the Florist entry (`-32.5, 0, 20.8`) and Uniforms entry (`-17.5, 0, 20.8`) at `1.65 m` eye height to confirm both the raw-brick door/transom cutouts and the bumper encroachment into the recessed soffit.
2. Walk straight through both shops (`-32.5` and `-17.5`) from `+Z` to `-Z` rear alley doors to confirm the `0.06 m` threshold step and interior colliders pass smoothly.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive walk-through check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_florist_uniforms.glb`).
- No surrounding `oxgate_mainnorth_c1` parking bays (`Row1`), parked `Car1`, or neighbouring `Shops1`–`Shops7` rendered in the isolated Blender proof.
