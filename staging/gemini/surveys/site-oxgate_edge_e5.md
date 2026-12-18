# Reserve visual site survey: `site-oxgate_edge_e5`

- **Reserve row:** `#185` (`site`, `oxgate_edge_e5`)
- **Verified placement:** cell `(-58, 79)` · scene `mods/base/blocks/oxgate_edge_e5.tscn` · pair `Buildings/DriveIn` (`oxgate_drive_in`) + `Buildings/TownLimit` (`kit_town_limit_sign`)
- **Measured live relationship:** `gapXZ = 1.42 m` · centre distance `60.8 m` · AABB overlap `(x=-1.42, y=+3.10, z=+2.44) m`
- **Status:** `keep` · **Next eligible key:** `site-oxgate_edge_n2`
- **Proof views:** [`site-oxgate_edge_e5_current.jpg`](site-oxgate_edge_e5_current.jpg) (Blender 5.3.0 EEVEE live two-model `.tscn` render) · [`site-oxgate_edge_e5_drawing.svg`](site-oxgate_edge_e5_drawing.svg)

## Question answered
> Trace the nearest public route past both and mark any obstruction or loss of sightline

- **Public route & sightline:** Road shoulder approach past `Buildings/TownLimit` (`kit_town_limit_sign`) toward `Buildings/DriveIn` (`oxgate_drive_in`) ticket booth, concession building, and screen.
- **Tightest clearance (human scale `1.75 m`, eye `1.65 m`):** 1.42 m minimum AABB corner offset at the road edge, with ~25 m wide unobstructed sightline from the sign to the drive-in screen, snack bar, and ticket canopy.

## Finding
- Worth keeping: `kit_town_limit_sign` stands cleanly on the roadside shoulder clear of the rotated drive-in entry lane and screen sightlines.

## Matching Godot in-game check
- Drive past `TownLimit` into `DriveIn` in `oxgate_edge_e5` (-58, 79) at seated driver eye height (`1.20 m`) and pedestrian eye height (`1.65 m`); confirm full view of the sign plaques and drive-in marquee.

## Missing evidence
- Missing: Godot live terrain check along the road ditch between `TownLimit` posts and drive-in lot apron.
