# Reserve visual site survey: `site-oxgate_flats_bottle_1`

- **Reserve row:** `#196` (`site`, `oxgate_flats_bottle_1`)
- **Verified placement:** cell `(-79, 95)` · scene `mods/base/blocks/oxgate_flats_bottle_1.tscn` · pair `Buildings/Laundromat` (`kit_laundromat_front`) + `Buildings/Grocery` (`kit_grocery`)
- **Measured live relationship:** `gapXZ = 0.00 m` · centre distance `21.5 m` · AABB overlap `(x=+0.09, y=+5.97, z=+14.28) m`
- **Status:** `survey-done` · **Next eligible key:** `site-oxgate_flats_kiln_1`
- **Proof views:** [`site-oxgate_flats_bottle_1_current.jpg`](site-oxgate_flats_bottle_1_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-oxgate_flats_bottle_1_drawing.svg`](site-oxgate_flats_bottle_1_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** South street frontage along Bottle Street (`oxgate_flats_bottle_1`, cell -79, 95) passing `Buildings/Grocery` (`kit_grocery`) directly into `Buildings/Laundromat` (`kit_laundromat_front`).
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** 0.00 m gap — `kit_grocery` east wall/canopy (`x = -4.96 m`) overlaps `kit_laundromat_front` west wall/canopy (`x = -5.05 m`) by `0.09 m` along `14.28 m` of shared depth.

## Finding
- Demonstrated problem: in `oxgate_flats_bottle_1.tscn`, `Grocery` (`x = -20.0`, half-width `15.04 m`) and `Laundromat` (`x = 0.0`, half-width `5.05 m`) collide by `0.09 m`, driving `kit_grocery`'s green canopy roof and yellow fascia directly into `kit_laundromat_front`'s brick wall and canopy post.

## Matching Godot in-game check
- Walk east along the south sidewalk of `oxgate_flats_bottle_1` (-79, 95) at `x = -5.00 m`, eye height (`1.65 m`); inspect the colliding canopy roof/fascia seam between `Grocery` and `Laundromat`.

## Missing evidence
- Missing: Godot live lighting capture checking z-fighting along the `0.09 m` overlapping brick side walls.
