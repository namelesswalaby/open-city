# Reserve visual planning study: `oxgate_emergency`

## Verified placement & source
- **Reserve row:** `#133` · `study-oxgate_emergency`
- **Anchor:** cell `-61,77` (`mods/base/maps/region.json` → `base:oxgate_hospital_c1`, `turn 0`), node `Emergency` in [oxgate_hospital_c1.tscn](../../../mods/base/blocks/oxgate_hospital_c1.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -25.0, 0, -1.0)` (unturned on the `50 × 62 m` emergency rectangle; `-Z` North red ambulance canopy faces Station Street)
- **Source script:** [art/oxgate_emergency.py](../../../art/oxgate_emergency.py) (blob `058ade67`)
- **Reuse:** `1` live instance (`oxgate_hospital_c1.tscn`); referenced by `tools/make_oxgate_hospital.py:13,62`.
- **Measured mesh (`mods/base/models/oxgate_emergency.glb`):** `2,664` triangles (`2,052` seen, `612` `solid-colonly`), `155,436` bytes, bounds `50.18 × 10.05 × 62.20 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** From Station Street (`-Z`), ambulances and visitors pull under the `50.00 × 8.00 m` crimson-banded drive-through canopy (`7.26 m` clear lane depth × `4.40 m` vertical headroom between the red-bumpered piers at `x = ±11.5, ±24.5`, giving `22.2 m` clear center opening), entering level (`0.04 m`) double portals: Ambulance Gurney Bay (`3.20 × 2.75 m` at `x = -8.0`) or Walk-In ER (`2.80 × 2.65 m` at `x = +8.0`).
- **Tightest clearance at human height (`1.75 m`):** `2.60 m` wide × `2.55 m` high at the South hospital-campus transfer doorway (`(0.0, 0.04, +31.0)`), `2.80 × 2.55 m` at the two interior cross-corridor doors dividing East Triage/Waiting from the West Gurney/Trauma corridor — all far wider than the `0.70 × 1.80 m` player and `2.2 m` stretcher/vehicle needs.

## Worth keeping (`keep`)
Purpose-built, readable ER architecture: the unmistakable crimson ambulance canopy fascia and bumper piers read cleanly from Station Street, the `4.40 m × 7.26 m` drive-through bay clears large vehicles effortlessly, ceiling strip lights seat flush in both canopy and interior soffits, and the split triage/trauma ground plan is wide open and grounded ([study-oxgate_emergency_current.jpg](study-oxgate_emergency_current.jpg)).

## Godot in-game check
Drive a Borg 220 through the North `-Z` ambulance canopy in cell `-61,77` (`oxgate_hospital_c1`) and walk inside both the Walk-In ER (`+8.0`) and Gurney Bay (`-8.0`) doors at `1.65 m` eye height: verify smooth roll-in over the `0.04 m` pad and clear passage through the trauma corridor to the South campus exit.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_emergency_current.jpg](study-oxgate_emergency_current.jpg)), measured ER ground plan & ambulance-canopy section ([study-oxgate_emergency_drawing.svg](study-oxgate_emergency_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of Station Street apron tie-in at `z = -31.0` in cell `-61,77`.
