# City-block public entrance survey: `entrance-statehouse_square-Buildings_NorthHall`

- **Post-index city-block pass (`RESERVE.md`):** block `statehouse_square` · entrance node `Buildings/NorthHall` · model `city_hall_old`
- **Verified placement:** `-6,-5` · scene `mods/base/blocks/statehouse_square.tscn`
- **Source:** `art/old_city.py` (blob `6052c076`) · GLB `mods/base/models/city_hall_old.glb` (`101464` bytes, `1860` tris, bbox `41.00 × 16.80 × 27.60 m`)
- **Status:** `survey-done` · **Next eligible key:** `entrance-walled_field-Buildings_FieldBarn`
- **Proof views:** [`entrance-statehouse_square-Buildings_NorthHall_current.jpg`](entrance-statehouse_square-Buildings_NorthHall_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`entrance-statehouse_square-Buildings_NorthHall_drawing.svg`](entrance-statehouse_square-Buildings_NorthHall_drawing.svg)

## Entrance & route measurement
- **Approach & sightlines (street / seated driver `1.20 m` / pedestrian `1.65 m`):** Civic square approach (-6, -5, paired with `city_hall_new`) up four 18.0 m wide stone steps through a six-column neoclassical portico (`x = ±1.5, ±4.5, ±7.5 m`) to the 3.0 x 4.6 m central closed doorway.
- **Tightest clearance & ground contact:** 1.90 m clear central intercolumniation between the inner column plinths (`x = ±1.5 m`, `1.10 m` base) behind four steps rising `1.20 m` over `1.00 m` run.

## Finding
- Demonstrated problem: the four monumental portico steps (`art/old_city.py:156-157`) use `0.30 m` tall risers with only `0.25 m` tread depth (`50 deg` pitch, climbing `1.20 m` in four knee-high steps) and have zero handrails or ramp access.

## Matching Godot in-game check
- Walk up the four front portico steps of `NorthHall` and `SouthHall` in `statehouse_square` (-6, -5) at pedestrian eye height (1.65 m); verify whether the `0.30 m` step risers snag player step-up height.

## Missing evidence
- Missing: Godot live player capsule step-up test on the `0.30 m` portico risers.
