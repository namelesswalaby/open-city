# Reserve visual site survey: `site-quarry_leap`

- **Reserve row:** `#217` (`site`, `quarry_leap`)
- **Verified placement:** cell `(78, 56)` · scene `mods/base/blocks/quarry_leap.tscn` · pair `Leap/Ledge` (`leap_lip`) + `Signs/LeapSign1` (`quarry_sign`)
- **Measured live relationship:** `gapXZ = 2.27 m` · centre distance `8.1 m` · AABB overlap `(x=-2.27, y=+0.26, z=+1.14) m`
- **Status:** `keep` · **Next eligible key:** `site-quarry_slip`
- **Proof views:** [`site-quarry_leap_current.jpg`](site-quarry_leap_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-quarry_leap_drawing.svg`](site-quarry_leap_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** Cliff-edge approach along `Leap/Ledge` (`leap_lip`) past warning post `Signs/LeapSign1` (`quarry_sign`) in cell (78, 56).
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** 2.27 m clear lateral offset from the concrete ramp edge to the warning sign post; unobstructed driver and pedestrian sightline to the cliff-edge hazard sign.

## Finding
- Worth keeping: `LeapSign1` stands cleanly `2.27 m` to the right of `Ledge` facing approaching traffic at eye height without intruding into the `6.50 m` concrete launch ramp.

## Matching Godot in-game check
- Approach `Ledge` in `quarry_leap` (78, 56) at driver (`1.20 m`) and pedestrian (`1.65 m`) eye height; confirm clear warning sign legibility `2.27 m` off the ramp edge.

## Missing evidence
- Missing: Godot live cliff-drop lighting and visibility check beyond the lip.
