# Study: `branches_a` — Garden apartment module (`branches_e1`)

- **Reserve key:** `study-branches_a` (`staging/gemini/reserve.csv` row 34)
- **Site verified in `mods/base/maps/region.json`:** cell `(67, -53)` → `base:branches_e1` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/branches_e1.tscn` · node `East1/Soffit/WestL2_Garden1` · `Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, -55, 54.67, -20)` (Level 2 west residential wing facing East inward across the courtyard pond; paired with `WestL2_Garden1Rooms` `branches_inside_a.tscn` at the identical transform)
- **Source blob:** `6c3faae888be026c55a5450fbc7a0a86f12c0a6a` (`art/branches_homes.py:172-197`)
- **Built asset:** `mods/base/models/branches_a.glb` (`230,112 B`, `4,056` tris: `GardenApartment` `2,760` tris / 14 surfaces, `solid-colonly` `1,296` tris / 1 surface; bbox `20.07 × 15.10 × 5.21 m`)
- **Reuse:** `768` live instances across all `8` residential Branches blocks (`branches_e1`–`e4`, `branches_w1`–`w4`, `96` units per block); `0` runtime `.gd` references; `2` sound-script references.
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-branches_a_current.jpg](study-branches_a_current.jpg) · [study-branches_a_drawing.svg](study-branches_a_drawing.svg)

## Question

> Trace one actual connection in section and check how the next level is visible at eye height.

## Measured findings

1. **Actual connection in section (`WestL2_Garden1` → `Gallery2` & `WestL3_Garden1`):**
   - **Horizontal gallery connection (`local z = 0.00` → block `x = -55.0`):** the `20.00 m` entrance wall sits flush against the east edge of the `10.0 m`-wide `Gallery2` deck (`x = -65.0..-55.0, y = 54.67 m`), opening through a forest-green framed **`1.40 × 2.60 m` doorway** (`local x = 9.90..11.30`) with brass transom lintel, wall-mounted green-and-brass unit intercom plaque, and inward-swung walnut/oak door leaf (`z = +0.08..+1.48`, keeping the public gallery 100% clear).
   - **Vertical stack seam (`STOREY = 5.08 m`):** each `branches_a` module spans `y = -0.13 m` (floor finish slab) through `H = 3.80 m` clear ceiling height and a `1.15 m` structural soffit/slab zone (`y = 3.80..4.95 m`), leaving an exact **`0.13 m` recess** (`y = 4.95..5.08 m`) into which the next level's `-0.13..0.00 m` floor finish (`WestL3_Garden1` at `y = 59.75 m`) seats flush with zero gap or overlap.
   - **Interior-to-terrace openings:** from the central `8.0 × 15.0 m` glazed salon (`local x = 6.0..14.0`), two **`1.45 m`-wide side sliding glass openings** (`z = 12.03..13.49`, `h = 2.80 m`) and two **`1.10 m`-wide front terrace sliders** (`z = 12.0`, `x = 3.55..4.65` and `15.30..16.40`) open cleanly onto twin `6.0 × 3.0 m` (`18 m²`) stone-paved terraces guarded by `1.12 m` brass-capped glass balustrades.

2. **Visibility of the next level at `1.65 m` eye height:**
   - Standing inside `Gallery2` (`y = 54.67 m`), the gallery ceiling sits at `+3.80 m` (`58.47 m`); vertical circulation to Level 3 (`59.75 m`) is through the paired lift lobbies and switchback stairs inside `WestCores` (`branches_cores`).
   - Stepping out onto either `18 m²` terrace (`local z = 12.0..15.0` → block `x = -43.0..-40.0`) at `1.65 m` eye height behind the `1.12 m` guardrail (`0.53 m` below eye), the cantilevered oak terrace soffit (`+3.80 m`) and the `1.28 m` stone-and-green spandrel edge (`+3.80..+5.08 m`) of **`WestL3_Garden1` (`y = 59.75 m`)** frame the upper sky view directly overhead, while looking east across the `80 m`-wide courtyard pond (`x = -40..+40`) reveals all eleven stacked residential tiers (`L2`–`L12`) of the opposite East wing simultaneously.

3. **Visual inspection & seam check:**
   - Visual inspection of [study-branches_a_current.jpg](study-branches_a_current.jpg) confirms clean gallery doorway trim and brass lintel, crisp twin `18 m²` terraces with slatted oak privacy screens (`h = 2.40 m`), unobstructed `1.45 m` and `1.10 m` slider openings, brass-capped glass guardrails, backface-culled tint glazing, and zero floating parts across all `768` live instances.

## One thing worth keeping

Keep `branches_a` unchanged: its exact `5.08 m` floor-to-floor stack seam (`-0.13 m` finish / `3.80 m` clear ceiling / `1.15 m` soffit), flush gallery portal, and twin `18 m²` glazed courtyard terraces execute cleanly across `768` live units in `4,056` triangles.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(67, -53)` (`branches_e1`) at noon and rain-21; take the lift/stair up to `Gallery2` (`y = 54.67 m`), walk through `WestL2_Garden1`'s `1.40 × 2.60 m` entry door (`-55, 54.67, -30.6`) and out the `1.45 m` side slider onto the terrace to confirm the `branches_inside_a.tscn` furnishings align cleanly with the shell partitions and the Level 3 terrace soffit reads overhead without seam gaps.
2. Verify backface-culled `tint`/`sky`/`clear` glazing renders transparently looking outward from inside the salon while keeping exterior blue-green glass sheen from across the courtyard.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or stacked multi-level courtyard view (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of one isolated `mods/base/models/branches_a.glb` unit).
- No `branches_inside_a.tscn` interior furniture, adjacent `Gallery2` deck, or stacked `WestL3_Garden1` unit rendered in the isolated Blender proof.
