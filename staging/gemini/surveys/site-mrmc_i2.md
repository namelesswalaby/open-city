# Reserve visual site survey: `site-mrmc_i2`

- **Reserve row:** `#178` (`site`, `mrmc_i2`)
- **Verified placement:** cell `(-66, 1)` · scene `mods/base/blocks/mrmc_i2.tscn` · pair `Buildings/Office1` (`mrmc_office`) + `Buildings/CarPark1` (`pharma_car_park`)
- **Measured live relationship:** `gapXZ = 1.50 m` · centre distance `44.2 m` · AABB overlap `(x=-1.50, y=+0.04, z=+34.60) m`
- **Status:** `keep` · **Next eligible key:** `site-mrmc_i3`
- **Proof views:** [`site-mrmc_i2_current.jpg`](site-mrmc_i2_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-mrmc_i2_drawing.svg`](site-mrmc_i2_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** South-to-north pedestrian walk along the 1.50 m gap between `Buildings/CarPark1` east edge (`x = -9.00 m`) and `Buildings/Office1` west rear wall (`x = -7.50 m`); the blue public entrance canopy sits cleanly on the opposite (+X) east face of the tower.
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** 1.50 m continuous unobstructed pedestrian strip between parking stall stops and the office rear wall; 0.00 m encroachment onto the opposite (+X) public entrance.

## Finding
- Worth keeping: `pharma_car_park` aligns neatly behind `mrmc_office` with a consistent `1.50 m` clearance corridor along the entire `34.60 m` rear facade and zero obstruction of the east public lobby canopy.

## Matching Godot in-game check
- Walk along `x = -8.25 m` in `mrmc_i2` (-66, 1) at eye height (`1.65 m`) between `CarPark1` and `Office1`; verify clean passage along the west face and clear loop around to the east blue canopy entrance.

## Missing evidence
- Missing: Godot live capture checking curb or sidewalk paint between the car park slab and `Office1` plinth.
