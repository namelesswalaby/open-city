# Reserve visual site survey: `site-wendwater_i1`

- **Reserve row:** `#232` (`site`, `wendwater_i1`)
- **Verified placement:** cell `(-3, -81)` · scene `mods/base/blocks/wendwater_i1.tscn` · pair `Buildings/Gatehouse1` (`pharma_gatehouse`) + `Buildings/Barrier1` (`pharma_barrier`)
- **Measured live relationship:** `gapXZ = 2.00 m` · centre distance `22.4 m` · AABB overlap `(x=-2.00, y=+1.15, z=+0.60) m`
- **Status:** `survey-done` · **Next eligible key:** `site-wendwater_i2`
- **Proof views:** [`site-wendwater_i1_current.jpg`](site-wendwater_i1_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-wendwater_i1_drawing.svg`](site-wendwater_i1_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** Factory entrance drive passing under `Buildings/Gatehouse1` (`pharma_gatehouse`) canopy beside `Buildings/Barrier1` (`pharma_barrier`) in cell (-3, -81).
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** 2.00 m lateral gap separating the east canopy leg from the barrier boom tip — leaving the entire 12.0 m gatehouse vehicle lane completely unguarded.

## Finding
- Demonstrated problem: in `wendwater_i1.tscn`, `Barrier1` (`6.00 m` red-and-white boom) is placed `2.00 m` outside the east edge of `Gatehouse1`'s canopy instead of across the vehicle lane beneath it, so cars drive straight through the gatehouse lane bypassing the closed barrier completely.

## Matching Godot in-game check
- Drive through `Gatehouse1` in `wendwater_i1` (-3, -81) at driver eye height (`1.20 m`); confirm the `12.0 m` canopy lane is wide open while `Barrier1` blocks empty ground `2.00 m` off to the side.

## Missing evidence
- Missing: Godot live road alignment check showing where the works access lane enters cell (-3, -81).
