# Visual Planning Study · `study-kit_backyards` (3-Variant Backyard Family)

## Verified site & source
- **Reserve row**: `study-kit_backyards` (`staging/gemini/reserve.csv`)
- **Question**: *Trace the address from the street to the threshold and identify the first sign of habitation*
- **Verified cell & block**: `(-80, 93)` -> `base:oxgate_flats_ash_0` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/YardN3` in `mods/base/blocks/oxgate_flats_ash_0.tscn` — `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -14.62, 0, -13.7)` (filling the rear half of the `9.75 m` Ash Street lot directly between `HouseN3`'s back kitchen steps and `ShedN3` on the `6.20 m` gravel `Alley`)
- **Family sources & GLBs (`161` live instances total across all 21 Flats blocks)**:
  - `kit_backyard_a`: `art/kit_backyard_a.py` (git blob `8419f4f15cccf6c09c79fd65dd2b928064013fb4`), `8.235 × 5.415 × 2.10 m`, `474` tris, `11` surfaces, no collider, **`63` live instances** — 4 raised dark-soil vegetable rows, galvanized T-post clothesline (`y = 1.98 m`) with 4 hanging laundry pieces, slatted compost bin, 2030 rain barrel with teal digital sensor cap.
  - `kit_backyard_c`: `art/kit_backyard_c.py`, `9.0 × 6.0 m` slot, `<= 600` tris, no collider, **`52` live instances** — green A-frame steel swing set (`2.25 m` tall) with 2 swings, yellow plastic slide, timber sandbox with toys, 2030 autonomous lawn-robot charging dock & docked mower.
  - `kit_backyard_b`: `art/kit_backyard_b.py`, `9.0 × 6.0 m` slot, `<= 600` tris, no collider, **`46` live instances** — `4.60 m` round above-ground pool (`1.20 m` tall) with pale blue water, A-frame ladder & filter pump, cedar house-side deck with 2 patio chairs, 2030 smart parcel locker box.
  - Zero `.gd` script overrides (`tools/make_oxgate_flats.py` distributes A/B/C across lots).
- **Proof & drawing**: [study-kit_backyards_current.jpg](study-kit_backyards_current.jpg) (Blender 5.3.0 EEVEE: house-side `-Z` and alley-side `+Z` eye-height `1.65 m` views of `kit_backyard_a`), [study-kit_backyards_drawing.svg](study-kit_backyards_drawing.svg)

## Answer to the row's question
Approaching `HouseN3` from the rear gravel `Alley` (past `ShedN3` at `z = -6.45`), `YardN3` (`kit_backyard_a`) provides the **immediate, unmistakable first sign of habitation** along the Flats alley corridor — hanging laundry on the `1.98 m` T-post clothesline, four tended dark-soil vegetable beds, the slatted compost bin, and the 2030 sensor-capped rain barrel by the house's rear kitchen steps (`1.15 m` clear central visual passage between the East clothesline and West garden plot; `0` collision mesh so players never snag walking between house and alley). Variants B (above-ground pool + cedar deck + parcel locker) and C (swing set + slide + sandbox + robot mower dock) extend that same lived-in address variety across `161` Flats backyards.

## Verdict: **KEEP** (one thing worth keeping as-is)
Keep all three backyard variants (`kit_backyard_a`, `kit_backyard_b`, `kit_backyard_c`) untouched:
- Single seen part (`<= 600` tris), zero grass mesh (inherits block lawn seamlessly), zero collider (smooth rear-yard traversal), every thin rope/chain/bar `>= 3.2 cm` so silhouettes read cleanly across a block, and all ground-contact bases rooted `-4` to `-6 cm` below grade.

## Matching in-game Godot check
- At `(-80, 93)` (`oxgate_flats_ash_0`), walk down the `6.20 m` gravel `Alley` at `1.65 m` eye height at noon and rain-21 to verify that `YardN1` (`_c`), `YardN3` (`_a`), and `YardN5` (`_c`) read crisply against the Flats grass, clear `HouseN3`'s rear steps (`z = -19.55` to `-17.7`) and `ShedN3`, and show zero floating parts.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 on block grass), frame GPU ms, or side-by-side alley render of `_b` and `_c` in-engine (no `.godot/` import cache in this staging worktree; live files remain untouched).
