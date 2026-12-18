# Reserve visual site survey: `site-oxgate_mainnorth_a1`

- **Reserve row:** `#199` (`site`, `oxgate_mainnorth_a1`)
- **Verified placement:** cell `(-63, 79)` · scene `mods/base/blocks/oxgate_mainnorth_a1.tscn` · pair `Buildings/Hotel` (`kit_road_hotel`) + `Bays/Row1` (`kit_bay_row_single_12`)
- **Measured live relationship:** `gapXZ = 0.00 m` · centre distance `12.8 m` · AABB overlap `(x=+32.40, y=+0.01, z=+0.29) m`
- **Status:** `survey-done` · **Next eligible key:** `site-oxgate_mainnorth_b1`
- **Proof views:** [`site-oxgate_mainnorth_a1_current.jpg`](site-oxgate_mainnorth_a1_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-oxgate_mainnorth_a1_drawing.svg`](site-oxgate_mainnorth_a1_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** Front parking bays (`Bays/Row1`, `kit_bay_row_single_12`) directly against the public south facade and porte-cochere of `Buildings/Hotel` (`kit_road_hotel`) in cell (-63, 79).
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** 0.00 m clear sidewalk — `Row1` parking stall stripes penetrate `0.29 m` into the hotel's front brick wall and entry columns across `32.40 m` of frontage.

## Finding
- Demonstrated problem: in `oxgate_mainnorth_a1.tscn`, `Bays/Row1` overlaps `Hotel`'s front footprint by `0.29 m` with zero pedestrian sidewalk or wheel-stop buffer, allowing parked cars to nose directly into the brick piers and lobby doorway.

## Matching Godot in-game check
- Walk along the south front of `Hotel` in `oxgate_mainnorth_a1` (-63, 79) at eye height (`1.65 m`) and park a Borg 220 in the middle stalls of `Row1`; confirm zero clear walkway past the porte-cochere columns.

## Missing evidence
- Missing: Godot live vehicle parking check with a Borg 220 in front of the recessed hotel lobby.
