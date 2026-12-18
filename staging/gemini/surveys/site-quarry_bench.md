# Reserve visual site survey: `site-quarry_bench`

- **Reserve row:** `#213` (`site`, `quarry_bench`)
- **Verified placement:** cell `(75, 53)` · scene `mods/base/blocks/quarry_bench.tscn` · pair `Conveyor/ConveyorFoot` (`conveyor_foot`) + `Rock/DrillRig` (`drill_rig`)
- **Measured live relationship:** `gapXZ = 0.04 m` · centre distance `17.7 m` · AABB overlap `(x=-0.04, y=+3.00, z=+3.20) m`
- **Status:** `keep` · **Next eligible key:** `site-quarry_crane`
- **Proof views:** [`site-quarry_bench_current.jpg`](site-quarry_bench_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-quarry_bench_drawing.svg`](site-quarry_bench_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** Quarry bench work deck linking `Conveyor/ConveyorFoot` (`conveyor_foot`) stair landing and `Rock/DrillRig` (`drill_rig`) in cell (75, 53).
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** ~6.0 m physical clear walkway between the crawler drill rig tracks and the conveyor stair base (world AABBs pass within 0.04 m only due to diagonal rotation).

## Finding
- Worth keeping: despite diagonal AABB proximity (`0.04 m`), the rendered live transforms confirm ~6.0 m of clean open bench between `DrillRig` and `ConveyorFoot`'s steel stair and hopper legs with unobstructed sightlines.

## Matching Godot in-game check
- Walk across the bench between `DrillRig` and `ConveyorFoot` in `quarry_bench` (75, 53) at eye height (`1.65 m`); confirm open circulation around the hopper legs and drill mast.

## Missing evidence
- Missing: Godot live terrain slope check on the stepped quarry rock bench.
