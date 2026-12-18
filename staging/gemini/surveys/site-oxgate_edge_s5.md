# Reserve visual site survey: `site-oxgate_edge_s5`

- **Reserve row:** `#190` (`site`, `oxgate_edge_s5`)
- **Verified placement:** cell `(-60, 85)` · scene `mods/base/blocks/oxgate_edge_s5.tscn` · pair `Buildings/Ditch` (`kit_ditch_culvert`) + `Buildings/FieldGate` (`kit_field_gate`)
- **Measured live relationship:** `gapXZ = 0.62 m` · centre distance `6.9 m` · AABB overlap `(x=+4.10, y=+1.14, z=-0.62) m`
- **Status:** `survey-done` · **Next eligible key:** `site-oxgate_edge_w3`
- **Proof views:** [`site-oxgate_edge_s5_current.jpg`](site-oxgate_edge_s5_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-oxgate_edge_s5_drawing.svg`](site-oxgate_edge_s5_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** Roadside culvert crossing (`Buildings/Ditch`, `kit_ditch_culvert`) to farm entry (`Buildings/FieldGate`, `kit_field_gate`) in cell (-60, 85).
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** 0.62 m lateral gap between the culvert crossing slab and the field gate gravel apron, with the culvert crossing pad offset beside the hinge post instead of centred on the 4.90 m gate opening.

## Finding
- Demonstrated problem: in `oxgate_edge_s5.tscn`, `Ditch`'s elevated culvert drive crossing sits off to the side of `FieldGate`'s gravel pad (`0.62 m` edge gap), so a tractor or vehicle leaving the `4.90 m` gate tracks straight toward the open green ditch trough instead of crossing over the buried culvert pipe.

## Matching Godot in-game check
- Stand at the road edge of `oxgate_edge_s5` (-60, 85) facing `FieldGate` at eye height (`1.65 m`); trace a vehicle line straight through the `4.90 m` gate opening and confirm it misses the culvert crossing apron.

## Missing evidence
- Missing: Godot live terrain cut/sink verification for `kit_ditch_culvert` alongside the road shoulder.
