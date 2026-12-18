# Reserve visual planning study: `quarry_crusher`

## Verified placement & source
- **Reserve row:** `#146` · `study-quarry_crusher`
- **Anchor:** cell `74,53` (`mods/base/maps/region.json` → `base:quarry_crusher`, `turn 0`), node `Crusher` in [quarry_crusher.tscn](../../../mods/base/blocks/quarry_crusher.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 28.0, 0, 0.0)` (straddles the `loading_bank` rail track; south stair & `5.0 m` gantry face `+Z`, `26 m` conveyor head runs east `+X`)
- **Source script:** [art/quarry_works.py](../../../art/quarry_works.py#L212-L321) (blob `278e18d9`)
- **Reuse:** `1` live instance (`quarry_crusher.tscn`); referenced by `tools/make_quarry_works.py`, `tools/check_quarry_ground.py`, `tools/make_quarry_drive_sounds.py`.
- **Measured mesh (`mods/base/models/quarry_crusher.glb`):** `3,072` triangles (`2,724` seen, `348` `solid-colonly`), `175,528` bytes, bounds `43.582 × 17.745 × 12.439 m` (`X × Y × Z`).

## Question answered
> *Draw the working envelope and locate the nearest human contact or obstruction.*

- **Working envelope:** `9.0 × 9.0 m` corrugated crusher tower perched `5.0..14.0 m` above four `0.90 m` concrete legs (`7.10 m` clear span between legs straddling the rail siding), housing the jaw-crusher frame (`y = 3.40..5.00 m`) where animated `quarry_jaw` and `quarry_flywheel` operate, topped by the `16.2 m` roof hopper and `26.0 m` east conveyor head falling at `25°` to a concrete trestle at `x = +18.0`.
- **Nearest human contact / obstruction:** A `1.20 m`-wide solid steel stair climbs the south face (`x = -13.5..-4.5, z = +5.60`, `y = 0.0..5.0 m`) to the `2.00 m`-wide south gantry (`x = -4.5..+4.5, y = 5.0 m`) with solid fall-guard rails (`1.10 m` high), leading to the shut gantry door; under the tower, the chute lip hangs at `y = 3.30 m` (clear above both `1.75 m` players and `2.10 m` stone wagons).

## Demonstrated problem (`survey-done`)
**Both `10.3 m`-long sloped yellow stair handrails float `1.00 m` in mid-air above the south stair with zero vertical stanchion posts** ([art/quarry_works.py](../../../art/quarry_works.py#L277-L295)):
- Matching `conveyor_foot` (`#103`), lines 286–287 draw both `0.05 × 0.05 m` yellow handrails (`c.beam((sx0, 1.0, gz ± 0.62), (sx1, CR_FLOOR + 1.0, gz ± 0.62))`) floating `1.00 m` parallel above the stair stringer across the entire `9.0 m` horizontal / `5.0 m` vertical climb with **zero vertical posts** connecting them down to the stair (whereas the horizontal gantry rail on lines 293–295 has posts every `2.0 m`).
- In [study-quarry_crusher_current.jpg](study-quarry_crusher_current.jpg) (right panel), both yellow handrails hover plainly detached in empty air above the stepped ramp.

## Godot in-game check
Walk up the south steel stair of `Crusher` in cell `74,53` (`quarry_crusher`) at `1.65 m` eye height: confirm both yellow stair rails hover completely unsupported `1.00 m` above the treads all the way to the `y = 5.0 m` gantry landing.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-quarry_crusher_current.jpg](study-quarry_crusher_current.jpg)), measured south elevation & stair-rail detail ([study-quarry_crusher_drawing.svg](study-quarry_crusher_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture showing `Crusher` assembled with animated `quarry_jaw` and `quarry_flywheel` over `LoadingBank` in cell `74,53`.
