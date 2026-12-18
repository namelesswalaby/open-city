# Reserve visual site survey: `site-oxgate_mainnorth_c1`

- **Reserve row:** `#201` (`site`, `oxgate_mainnorth_c1`)
- **Verified placement:** cell `(-61, 79)` · scene `mods/base/blocks/oxgate_mainnorth_c1.tscn` · pair `Buildings/Florist` (`kit_florist_uniforms`) + `Bays/Row1` (`kit_bay_row_single_12`)
- **Measured live relationship:** `gapXZ = 0.00 m` · centre distance `13.7 m` · AABB overlap `(x=+30.14, y=+0.01, z=+0.09) m`
- **Status:** `survey-done` · **Next eligible key:** `site-oxgate_mainsouth_a1`
- **Proof views:** [`site-oxgate_mainnorth_c1_current.jpg`](site-oxgate_mainnorth_c1_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-oxgate_mainnorth_c1_drawing.svg`](site-oxgate_mainnorth_c1_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** Front parking bays (`Bays/Row1`, `kit_bay_row_single_12`) directly against the paired shopfronts of `Buildings/Florist` (`kit_florist_uniforms`) in cell (-61, 79).
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** 0.00 m clear sidewalk — `Row1` stall markings extend `0.09 m` directly to the recessed storefronts and open entrance doors along `30.14 m` of frontage.

## Finding
- Demonstrated problem: in `oxgate_mainnorth_c1.tscn`, `Bays/Row1` butts directly into `Florist`'s front wall (`0.09 m` overlap) with zero pedestrian walkway, leaving no clear path past parked cars to either open shop doorway.

## Matching Godot in-game check
- Walk across the front of `Florist` in `oxgate_mainnorth_c1` (-61, 79) at eye height (`1.65 m`); verify that both open doorways exit straight into the painted parking stalls with zero sidewalk buffer.

## Missing evidence
- Missing: Godot live check of parked vehicles in front of the florist and uniform-shop doors.
