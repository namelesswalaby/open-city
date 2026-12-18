# Reserve visual planning study: `oxgate_clinic`

## Verified placement & source
- **Reserve row:** `#131` · `study-oxgate_clinic`
- **Anchor:** cell `-60,77` (`mods/base/maps/region.json` → `base:oxgate_clinic_a1`, `turn 0`), node `Clinic` in [oxgate_clinic_a1.tscn](../../../mods/base/blocks/oxgate_clinic_a1.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0, -18.0)` (unturned on the `72 × 36 m` clinic rectangle; `+Z` South faces clinic parking, `-Z` North faces Station Street)
- **Source script:** [art/oxgate_clinic.py](../../../art/oxgate_clinic.py) (blob `f1807f12`)
- **Reuse:** `1` live instance (`oxgate_clinic_a1.tscn`); referenced by `tools/make_oxgate_hospital.py:71` and `tools/plan_oxgate_crossroads.py:217`.
- **Measured mesh (`mods/base/models/oxgate_clinic.glb`):** `3,576` triangles (`2,664` seen, `912` `solid-colonly`), `202,524` bytes, bounds `72.22 × 14.85 × 36.22 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Level zero-step (`0.04 m` slab) sheltered `1.80 m`-deep recessed portals on both South (`+Z` parking, `2.80 × 2.55 m` open double door) and North (`-Z` Station St, `2.60 × 2.50 m` open double door), framed cleanly by precast piers at `x = ±2.60 m` (`4.72 m` clear pier opening) and `4.05 m` soffit height.
- **Tightest clearance at human height (`1.75 m`):** `2.60 m` wide × `2.50 m` high at the North Station Street double doorway (`2.80 × 2.55 m` South); inside the `28.0 × 32.0 m` walkable reception lobby, the central sightline clears the directory kiosk (`x = -3.80`) and maple registration desk (`x = +9.60`) with `> 6.0 m` clear aisle width — well above the `0.70 × 1.80 m` player.

## Worth keeping (`keep`)
Clean institutional precast architecture with exact footprint discipline: level zero-step entry thresholds, flush interior ceiling lighting (`y = 4.19..4.25` against `4.24 m` soffit), clear cobalt band and blank `sign_panel` boards on both faces, and crisp walkable reception furnishings with zero floating parts ([study-oxgate_clinic_current.jpg](study-oxgate_clinic_current.jpg)).

## Godot in-game check
Walk through `Clinic` in cell `-60,77` (`oxgate_clinic_a1`) from the South parking lot to Station Street at `1.65 m` eye height: verify the `0.04 m` flush roll-in thresholds on both portals and the bright terrazzo reception hall interior.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_clinic_current.jpg](study-oxgate_clinic_current.jpg)), measured lobby plan & portal section ([study-oxgate_clinic_drawing.svg](study-oxgate_clinic_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture in cell `-60,77` (`oxgate_clinic_a1` parking-apron alignment untested in engine).
