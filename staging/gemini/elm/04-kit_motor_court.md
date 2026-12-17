# Row 04 · `kit_motor_court` (Anchor · `oxgate_strip_2w`)

- **Cell · scene · child**: `-65,77` · `mods/base/blocks/oxgate_strip_2w.tscn` · `Buildings/Anchor`
- **Scene transform**: `Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, -32.0, 0, -6.0)` (local `+Z` gallery faces East toward Elm Street; local `-X` West Registration Office sits at the South end of the building on `2w`)
- **Source**: `art/kit_motor_court.py` (git blob `20536fe5d9da1a94348ef9288ce4a7f5695dc735`)
- **Reuse count & every use**: **1 live instance** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_2w.tscn` (`1`)
  - `tools/make_oxgate_crossroads.py:29` (`"motel": ("kit_motor_court", 60.0, 12.0, 8.5)`)
  - `tools/plan_oxgate_crossroads.py:108`
- **Metrics (live untouched GLB)**: `5,940` tris (`4,752` seen across `21` surfaces + `1,188` `solid-colonly`), `334,252` bytes, bbox `60.64 × 12.45 × 8.50 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, street `h = 1.25 m` + close registration door/gallery `h = 1.65 m`): [04-kit_motor_court_current.jpg](04-kit_motor_court_current.jpg)
- Measured elevation & cross-section drawing: [04-kit_motor_court_drawing.svg](04-kit_motor_court_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Find registration at the west end before the repeating rooms. Show a 1.40 × 2.25 clear door and the 3.20 gallery in section.*

- **What already works**: The `60.00 × 12.00 m` motor court differentiates the West Registration Office (`x = -30.0..-22.0`) in warm red brick under a `7.60 × 0.90 m` blank `sign_panel` at the eave, cleanly ahead of the stair alcove, open Guest Room 101 (`1.10 × 2.15 m`), and repeating sandstone-stucco rooms. Both the `1.40 × 2.25 m` clear office door (`x = -25.80`) and the `3.20 m` second-floor outside gallery (`2.40 m` deep with teal railings and twin walkable 16-step stairs) are geometrically sound.
- **Orientation note on `2w`**: Because `oxgate_strip_2w` turns local `+Z` East (`+90°` Y), local `-X` (West Registration) sits at the South end of the building — visible first to northbound drivers, while southbound drivers pass the repeating rooms first.
- **Human contact point (`1.75 m` / `1.65 m` eye)**: The `1.40 × 2.25 m` office doorway has bare brick jambs with no white trim frame or pull handle; the high `sign_panel` (`y = 6.95 m`) sits above the gallery slab out of sidewalk sightlines; inside, the lobby waiting bench (`x = -29.10`) floats without legs and the `4.60 m` desk top is bare.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Frame the `1.40 × 2.25 m` registration door in `trim` jambs/header and hang a compact double-sided teal-and-`lamp_motel` entry blade beneath the `3.20 m` gallery fascia (`y = 2.85 m`) so drivers from BOTH directions pick out Registration immediately; add grounded legs to the lobby waiting bench.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_2w`, noon & rainy `21:00`), GPU ms, and interactive stair/gallery walk & waiting-bench seat test with `human_rig`.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single registration door trim/blade & grounded bench pass (`1` live instance).
