# Reserve visual site survey: `site-oxgate_mainnorth_b1`

- **Reserve row:** `#200` (`site`, `oxgate_mainnorth_b1`)
- **Verified placement:** cell `(-62, 79)` · scene `mods/base/blocks/oxgate_mainnorth_b1.tscn` · pair `Buildings/Restaurant` (`kit_family_restaurant`) + `Bays/Row1` (`kit_bay_row_single_12`)
- **Measured live relationship:** `gapXZ = 0.00 m` · centre distance `13.7 m` · AABB overlap `(x=+14.84, y=+0.01, z=+0.39) m`
- **Status:** `survey-done` · **Next eligible key:** `site-oxgate_mainnorth_c1`
- **Proof views:** [`site-oxgate_mainnorth_b1_current.jpg`](site-oxgate_mainnorth_b1_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-oxgate_mainnorth_b1_drawing.svg`](site-oxgate_mainnorth_b1_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** Front parking bays (`Bays/Row1`, `kit_bay_row_single_12`) directly against the covered entry porch of `Buildings/Restaurant` (`kit_family_restaurant`) in cell (-62, 79).
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** 0.00 m clear sidewalk — `Row1` stall markings overlap the family restaurant's front porch slab and timber columns by `0.39 m`.

## Finding
- Demonstrated problem: in `oxgate_mainnorth_b1.tscn`, `Bays/Row1` runs `0.39 m` under the restaurant's front porch edge and right into the timber porch columns with no curb or walkway, obstructing front-door access whenever stalls are occupied.

## Matching Godot in-game check
- Walk along the covered porch of `Restaurant` in `oxgate_mainnorth_b1` (-62, 79) at eye height (`1.65 m`); confirm the white stall stripes touching the porch posts and zero front curb separation.

## Missing evidence
- Missing: Godot live vehicle parking test in front of the restaurant porch steps.
