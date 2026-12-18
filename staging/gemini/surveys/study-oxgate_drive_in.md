# Reserve visual planning study: `oxgate_drive_in`

## Verified placement & source
- **Reserve row:** `#132` · `study-oxgate_drive_in`
- **Anchor:** cell `-58,79` (`mods/base/maps/region.json` → `base:oxgate_edge_e5`, `turn 0`), node `DriveIn` in [oxgate_edge_e5.tscn](../../../mods/base/blocks/oxgate_edge_e5.tscn)
- **Scene transform:** `Transform3D(0.78801, 0, -0.61566, 0, 1, 0, 0.61566, 0, 0.78801, 0.0, 0, -4.0)` (angled `~38°` on the east edge parcel so the `-Z` billboard back greets highway traffic)
- **Source script:** [art/oxgate_drive_in.py](../../../art/oxgate_drive_in.py) (blob `e3028122`)
- **Reuse:** `1` live instance (`oxgate_edge_e5.tscn`); referenced by `tools/make_oxgate_edge.py:77`.
- **Measured mesh (`mods/base/models/oxgate_drive_in.glb`):** `1,908` triangles (`1,368` seen, `540` `solid-colonly`), `113,820` bytes, bounds `36.861 × 16.87 × 83.875 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Vehicles enter through the dual-lane mid-century ticket booth & canopy gate at the south `+Z` end (`z ≈ +42 m`, twin lanes flanking the teal ticket booth), fan across the viewing field past the inner `R = 24 m` speaker-post arc, and walk into the central `14.0 × 9.0 m` concession & projection hut (`z = +18.0 m`) via open West (`x = -7.0`) and East (`x = +7.0`) doorways.
- **Tightest clearance at human height (`1.75 m`):** `2.00 m` wide × `2.30 m` high at both open concession-hut snack-bar doors (`FLOOR_Y = 0.06 m`), opening onto a `4.50 m`-deep clear east–west hall in front of the `8.40 m` aqua snack counter — well clear of the `0.70 × 1.80 m` player.

## Worth keeping (`keep`)
Unmistakable Americana edge landmark: the `24.0 × 12.0 m` crimson-framed projection screen (`y = 4.6..16.6 m`) with `18.4 × 5.2 m` blank rear billboard, walkable twin-door concession & projection hut, dual-lane ticket canopy, and curved speaker-post arc all ground solidly (`-0.25 m` footings) with zero floating parts ([study-oxgate_drive_in_current.jpg](study-oxgate_drive_in_current.jpg)).

## Godot in-game check
Drive past the south ticket canopy in cell `-58,79` (`oxgate_edge_e5`), park facing the `24 × 12 m` screen, and walk through the central concession hut (`2.00 × 2.30 m` doors) at `1.65 m` eye height: verify all pier footings and speaker posts seat cleanly in the gravel fan.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_drive_in_current.jpg](study-oxgate_drive_in_current.jpg)), measured compound plan & screen-to-hut section ([study-oxgate_drive_in_drawing.svg](study-oxgate_drive_in_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of the gravel fan ramp paint and ticket-lane drive-through width in cell `-58,79`.
