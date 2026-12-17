# Row 10 · `kit_strip_mall_unit` (Bays1 · `oxgate_strip_7w`, rechecked at `9e`)

- **Cell · scene · child**: `-65,82` · `mods/base/blocks/oxgate_strip_7w.tscn` · `Buildings/Bays1`..`Bays7` (rechecked at `mods/base/blocks/oxgate_strip_9e.tscn`, `Bays1`..`Bays7`)
- **Scene transforms**:
  - `7w`: 7 consecutive bays at `x = -25.7`, `z = -3.0, +3.0, +9.0, +15.0, +21.0, +27.0, +33.0` (`6.0 m` pitch, local `+Z` faces East)
  - `9e`: 7 consecutive bays at `x = +23.7`, `z = -3.0..+33.0` (`6.0 m` pitch, local `+Z` faces West)
- **Source**: `art/kit_strip_mall_unit.py` (git blob `5e4c30178c1ddb16d113bdf49fb77116253bc02b`)
- **Reuse count & every use**: **150 live instances across 20 scenes** (highest-multiplier building kit on Elm Street; zero `.gd` script overrides):
  - `oxgate_strip_1e`, `1w`, `2e`, `3e`, `4e`, `4w`, `5e`, `5w`, `6e`, `6w`, `7e`, `7w`, `8e`, `8w`, `9e` (`7` each = `105`)
  - `oxgate_mainnorth_c1` (`7`), `oxgate_mainsouth_a1` (`7`), `b1` (`9`), `c1` (`11`), `d1` (`11`) (`45`)
  - `tools/make_oxgate_crossroads.py:34`, `tools/make_oxgate_hospital.py:132`
- **Metrics (live untouched GLB)**: `1,104` tris (`768` seen across `19` surfaces + `336` `solid-colonly`), `72,572` bytes, bbox `6.00 × 14.18 × 5.43 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & shared-seam drawing only; no code/GLB patch staged).

## Evidence

- Current view — 3 tiled neighbours + zoomed shared-seam inspection at `x = ±3.00` (Blender 5.3.0 EEVEE, `58°`/`52°` vFOV): [10-kit_strip_mall_unit_current.jpg](10-kit_strip_mall_unit_current.jpg)
- Measured two-bay elevation & enlarged shared-seam plan detail: [10-kit_strip_mall_unit_drawing.svg](10-kit_strip_mall_unit_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Check the 6 × 11 storefront as a row of six and at 9e. Draw the shared seam once. No extra surface or duplicate trim per neighbour.*

- **What already works**: Exact `6.00 m` tiling width (`size_m[0] = 6.00`), crisp standing-seam bronze mansard canopy (`y = 2.95 m` clear walk), dark-bronze framed `1.15 × 2.20 m` doorway and `3.40 m` display glass (lower sill bar already stops cleanly at the door jamb), blank `5.64 × 0.86 m` sign panel, and ultra-lean `1,104` tris.
- **Shared-seam defect caught in live render (`10-kit_strip_mall_unit_current.jpg`, right panel)**: Every unit places two `0.34 m` brick walkway columns at `x = ±2.82` (outer faces at `±2.99`), leaving a visible **`2 cm` vertical dark slot** right down the center of every shared interior column across all 20 strip centers (`7w` and `9e` alike), while the `0.36 m` dark-brick plinths and `stucco_trim` caps kiss at exact `x = ±3.00` with duplicate overlapping trim faces!
- **Human contact point (`1.75 m` / `1.65 m` eye)**: A pedestrian walking along the `2.20 m` covered sidewalk passes each doubled column seam at arm's reach, directly viewing the `2 cm` slot and `1.15 × 2.20 m` door jamb.
- **Proposed improvement (one concrete seam fix, `+0` surfaces `19 -> 19`, `+0` triangles, zero duplicate trim)**: Make each walkway column a flush `0.22 m` half-pier (`x = ±2.89`, outer face at exact `±3.00`) whose plinth and cap step out in Z only (keeping exact `0.22 m` X width flush to `±3.00`), so every pair of neighbours merges into one solid `0.44 m` pier with zero gap and zero duplicate/overlapping trim across all `150` live instances.

## Missing Checks

- Live Godot runtime capture (`7w` & `9e` rows of 7, noon & rainy `21:00`), repeated-street GPU ms across `150` instances, and seam flicker check in motion.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the zero-cost flush half-pier seam fix (strictly `+0` surfaces, `+0` tris across `150` live uses).
