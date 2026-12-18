# Reserve visual planning study: `oxgate_nursing_home`

## Verified placement & source
- **Reserve row:** `#138` · `study-oxgate_nursing_home`
- **Anchor:** cell `-60,78` (`mods/base/maps/region.json` → `base:oxgate_clinic_a2`, `turn 0`), node `NursingHome` in [oxgate_clinic_a2.tscn](../../../mods/base/blocks/oxgate_clinic_a2.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0, 13.0)` (unturned on the `72 × 46 m` nursing rectangle; `+Z` South arrival veranda faces University Ave, `-Z` North faces clinic parking)
- **Source script:** [art/oxgate_nursing_home.py](../../../art/oxgate_nursing_home.py) (blob `d7c9b05f`)
- **Reuse:** `1` live instance (`oxgate_clinic_a2.tscn`); referenced by `tools/make_oxgate_hospital.py:71`.
- **Measured mesh (`mods/base/models/oxgate_nursing_home.glb`):** `7,668` triangles (`6,444` seen, `1,224` `solid-colonly`), `426,372` bytes, bounds `72.60 × 11.68 × 46.60 m` (`X × Y × Z`).

## Question answered
> *Trace the address from the street to the threshold and identify the first sign of habitation.*

- **Street-to-threshold address:** From University Avenue (`+Z`), visitors enter the sheltered `36.0 × 6.0 m` landscaped courtyard framed by the two rose-tan brick resident wings (`18.0 × 46.0 m` each), pass beneath the gabled white-columned residential veranda (`3.60 m` deep, columns spaced at `x = ±2.40, ±6.00 m` giving `4.38 m` clear center opening), and cross the flush zero-step (`0.04 m`) threshold through open `2.60 × 2.50 m` double doors (`2.60 × 2.50 m` tightest doorway clearance on both South & North entries).
- **First sign of habitation:** Warm residential rose-tan brick, sage-green shuttered domestic windows, painted porch columns on brick plinths, and broad `7.60 m` sunlit picture windows flanking the open veranda doors revealing the warm oak-floored Community Day Room with sofas, activity tables, and hearth inside.

## Worth keeping (`keep`)
Strong, distinctly domestic Midwest character within the medical campus: warm H-plan courtyard massing, clean 4-slope hipped shingle roofs (`11.20 m` ridge), zero-step wheelchair access across both verandas and the `35 × 32 m` Day Room, and well-proportioned porch columns aligned clear of the `2.60 m` double portals ([study-oxgate_nursing_home_current.jpg](study-oxgate_nursing_home_current.jpg)).

## Godot in-game check
Walk from University Avenue (`-60,78`, `oxgate_clinic_a2`) under the South gabled arrival porch into the oak-floored Day Room and out the North parking veranda at `1.65 m` eye height: verify wheelchair-level thresholds (`0.04 m`) and warm residential interior readability through the sunlit picture windows.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_nursing_home_current.jpg](study-oxgate_nursing_home_current.jpg)), measured H-plan & veranda section ([study-oxgate_nursing_home_drawing.svg](study-oxgate_nursing_home_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of the University Ave street-to-courtyard transition in cell `-60,78`.
