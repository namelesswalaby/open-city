# Reserve visual planning study: `oxgate_hospital_wing`

## Verified placement & source
- **Reserve row:** `#135` · `study-oxgate_hospital_wing`
- **Anchor:** cell `-61,78` (`mods/base/maps/region.json` → `base:oxgate_hospital_c2`, `turn 0`), node `Wing` in [oxgate_hospital_c2.tscn](../../../mods/base/blocks/oxgate_hospital_c2.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -15.0, 0, -48.5)` (unturned on the `70 × 33 m` wing rectangle; `+Z` South donor frieze faces University Ave)
- **Source script:** [art/oxgate_hospital_wing.py](../../../art/oxgate_hospital_wing.py) (blob `6a2f73bc`)
- **Reuse:** `1` live instance (`oxgate_hospital_c2.tscn`); referenced by `tools/make_oxgate_hospital.py:14,63`.
- **Measured mesh (`mods/base/models/oxgate_hospital_wing.glb`):** `4,248` triangles (`3,660` seen, `588` `solid-colonly`), `239,596` bytes, bounds `70.22 × 18.29 × 33.22 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** From University Ave / staff parking (`+Z`), visitors enter the `1.80 m`-deep recessed South loggia (`0.04 m` flush zero-step threshold, `4.20 m` soffit) through open `2.80 × 2.65 m` double doors into the walkable ground-floor Pavilion Lobby; secondary campus portals open on North (`-Z`) and West (`-X`).
- **Tightest clearance at human height (`1.75 m`):** `2.40 m` wide × `2.50 m` high at the North (`-Z`) and West (`-X`) campus doors (`2.80 × 2.65 m` South main portal), well clear of the `0.70 × 1.80 m` player across the open terrazzo pavilion atrium.

## Worth keeping (`keep`)
Cohesive warm-limestone & champagne-bronze companion to the main hospital: clean `70.0 × 33.0 m` footprint discipline, prominent blank donor-frieze (`24.0 × 1.65 m`) and entrance (`12.0 × 0.90 m`) `sign_panel` boards, flush lighting, and open zero-step entry loggia with zero floating geometry ([study-oxgate_hospital_wing_current.jpg](study-oxgate_hospital_wing_current.jpg)).

## Godot in-game check
Approach `Wing` from University Ave in cell `-61,78` (`oxgate_hospital_c2`) and walk straight through the South recessed loggia to the North Emergency-facing and West Hospital-facing campus doors at `1.65 m` eye height.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_hospital_wing_current.jpg](study-oxgate_hospital_wing_current.jpg)), measured pavilion plan & loggia section ([study-oxgate_hospital_wing_drawing.svg](study-oxgate_hospital_wing_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of the wing-to-hospital campus walk in cell `-61,78`.
