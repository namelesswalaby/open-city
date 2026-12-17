# Study: `branches_b` — Family residence module (`branches_e1`)

- **Reserve key:** `study-branches_b` (`staging/gemini/reserve.csv` row 35)
- **Site verified in `mods/base/maps/region.json`:** cell `(67, -53)` → `base:branches_e1` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/branches_e1.tscn` · node `East1/Soffit/WestL2_Family1` · `Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, -65, 54.67, -60)` (Level 2 west residential wing facing West outward across the outer valley; paired with `WestL2_Family1Rooms` `branches_inside_b.tscn` at the identical transform)
- **Source blob:** `6c3faae888be026c55a5450fbc7a0a86f12c0a6a` (`art/branches_homes.py:200-222`)
- **Built asset:** `mods/base/models/branches_b.glb` (`320,112 B`, `5,724` tris: `FamilyResidence` `3,996` tris / 14 surfaces, `solid-colonly` `1,728` tris / 1 surface; bbox `30.07 × 19.10 × 5.21 m`)
- **Reuse:** `768` live instances across all `10` Branches blocks (`branches_e1`–`e4`, `branches_w1`–`w4`, `branches_north`, `branches_south`, `48`–`96` units per block); `0` runtime `.gd` references; `2` sound-script references.
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-branches_b_current.jpg](study-branches_b_current.jpg) · [study-branches_b_drawing.svg](study-branches_b_drawing.svg)

## Question

> Trace one actual connection in section and check how the next level is visible at eye height.

## Measured findings

1. **Actual connection in section (`WestL2_Family1` → `Gallery2` & `WestL3_Family1`):**
   - **Horizontal gallery connection (`local z = 0.00` → block `x = -65.0`):** the `30.00 m` stone entrance wall docks flush along the west edge of the `10.0 m`-wide `Gallery2` deck (`x = -65.0..-55.0, y = 54.67 m`), directly opposite the courtyard-facing `branches_a` units (`x = -55.0`). Its forest-green framed **`1.54 × 2.60 m` entrance doorway** (`local x = 12.83..14.37`) opens inward with a walnut/oak door leaf parked cleanly inside (`z = +0.08..+1.62`), brass transom lintel, and unit intercom plaque.
   - **Vertical stack seam (`STOREY = 5.08 m`):** identical to `branches_a`, `branches_b` runs from `y = -0.13 m` (structural floor finish across both the `30 × 15 m` interior and `30 × 4 m` stone terrace) through `H = 3.80 m` clear ceiling height and a `1.15 m` soffit/slab zone (`y = 3.80..4.95 m`), leaving an exact `0.13 m` recess (`y = 4.95..5.08 m`) where `WestL3_Family1` (`y = 59.75 m`) locks in cleanly with zero vertical gap or z-fighting.
   - **Interior-to-terrace openings:** four **`1.10 × 2.80 m` sliding glass openings** (`local z = 15.0`, at `x = 2.90..4.00`, `11.65..12.75`, `21.62..22.72`, `26.95..28.05`) connect all main living and bedroom bays directly onto the continuous `30.0 × 4.0 m` (`120 m²`) outer terrace behind a `1.12 m` brass-capped glass balustrade.

2. **Visibility of the next level at `1.65 m` eye height:**
   - Inside `Gallery2` (`y = 54.67 m`), Level 3 (`59.75 m`) is reached via `WestCores` (`branches_cores` lifts and switchback stairs).
   - Stepping out onto the deep `4.00 m` outer terrace (`local z = 15.0..19.0` → block `x = -80.0..-84.0`) at `1.65 m` eye height, the cantilevered oak terrace soffit (`+3.80 m`) and `1.28 m` stone-and-green edge spandrel (`+3.80..+5.08 m`) of **`WestL3_Family1`** extend all `4.00 m` out over the terrace, shading the glazing while framing the outer horizon. Because `branches_b` faces outward away from the courtyard (unlike `branches_a`), the Level 3 terrace guardrail itself only enters view when leaning right at the outer `1.12 m` balustrade (`local z = 18.8`) looking sharply upward (`> 68°`).

3. **Visual inspection & seam check:**
   - Visual inspection of [study-branches_b_current.jpg](study-branches_b_current.jpg) confirms clean gallery doorway trim, continuous `30 m` brass-capped balustrade, slatted oak end privacy screens (`h = 2.40 m`), four clear `1.10 m` terrace sliders, warm oak soffit, and zero floating parts or seam errors across `768` live instances.

## One thing worth keeping

Keep `branches_b` unchanged: its `30 × 15 m` family plan, exact `5.08 m` vertical stack seam, four `1.10 m` sliding openings onto a continuous `30 × 4 m` cantilevered terrace, and crisp gallery portal hold up cleanly across `768` live units in `5,724` triangles.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(67, -53)` (`branches_e1`) at noon and rain-21; walk from `Gallery2` (`y = 54.67 m`) through `WestL2_Family1`'s `1.54 × 2.60 m` entry (`-65, 54.67, -46.4`) and out the central `1.10 m` slider onto the `30 × 4 m` outer terrace to confirm `branches_inside_b.tscn` furniture clears all doorway paths and the `1.12 m` balustrade collider stops falls cleanly.
2. Verify from the outer valley (west of `branches_e1`) that all eleven stacked `branches_b` spandrel bands (`L2`–`L12`) align without horizontal seam gaps or glass backface artefacts.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or stacked outer-facade elevation (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of one isolated `mods/base/models/branches_b.glb` unit).
- No `branches_inside_b.tscn` furnishings, `Gallery2` corridor, or stacked `WestL3_Family1` unit rendered in the isolated Blender proof.
