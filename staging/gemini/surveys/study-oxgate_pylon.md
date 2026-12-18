# Reserve visual planning study: `oxgate_pylon` (18-model highway strip family)

## Verified placement & source
- **Reserve row:** `#139` · `study-oxgate_pylon` (family of `18` pad signs `oxgate_pylon_1e`..`9w`; primary studied: `oxgate_pylon_1e`)
- **Anchor:** cell `-64,76` (`mods/base/maps/region.json` → `base:oxgate_strip_1e`, `turn 0`), node `Buildings/Sign` in [oxgate_strip_1e.tscn](../../../mods/base/blocks/oxgate_strip_1e.tscn#L116-L119)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -26.8, 0, 4.0)` (`metadata/pad = false`; stands on the `12.0 m`-wide green highway verge `x = -33.0`, facing `+Z` South and `-Z` North straight down the highway)
- **Source script:** [art/oxgate_pylons.py](../../../art/oxgate_pylons.py) (blob `2b7f4b05`)
- **Reuse:** `18` live instances across `oxgate_strip_1e.tscn`..`9w.tscn` (`1` unique pylon per highway strip pad).
- **Measured mesh (`mods/base/models/oxgate_pylon_1e.glb`):** `7,272` triangles (`7,212` seen, `60` `solid-colonly`), `398,644` bytes, bounds `6.00 × 8.00 × 0.90 m` (`X × Y × Z`).

## Question answered
> *Mark the first point the correct turn is legible and identify any obstruction.*

- **First legibility distance:** Centered at `y = 7.20 m` (`6.00 × 1.60 m` lit center-name cabinet, e.g. `"STATION SQUARE"`, with `5.40 × 0.80 m` anchor panel `"PRAIRIE MEDICAL"` at `y = 5.85 m` and optional `"SPACE AVAILABLE"` panel below), both `+Z` and `-Z` faces sit square across the North–South highway verge and read clearly from `~100–130 m` ahead of each shopping-center turn-in.
- **Obstruction check:** `oxgate_strip_1e.tscn` enforces a `7.0 m` tree-clear radius around `(-26.8, 4.0)` (`"clear": [[-26.8, 4.0, 7.0]]`), keeping verge oaks/poplars (`5.0–8.0 m` tall) clear of the sign's immediate envelope, while the `4.50 m` clear gap between the twin steel posts (`x = ±2.40 m`) keeps ground-level driveway sightlines completely open from `y = 0.60 m` up to `y = 5.45 m`.

## Worth keeping (`keep`)
Exemplary two-sided highway-strip pylon family: grounded `5.80 × 0.60 × 0.90 m` concrete plinth, crisp twin steel posts (`8.00 m`), properly oriented stroke lettering on both `+Z` and `-Z` faces via `(s, 0)` (zero mirror/overlap errors), clean tenant-panel stacking, and dedicated `7.0 m` verge tree clearance in the block scenes ([study-oxgate_pylon_current.jpg](study-oxgate_pylon_current.jpg)).

## Godot in-game check
Drive north and south along Oxgate's highway strip past `oxgate_strip_1e` (`-64,76`) at dusk and noon: confirm `"STATION SQUARE"` and `"PRAIRIE MEDICAL"` read cleanly from `100 m+` in both directions and that no scattered verge trees block the upper cabinet.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render of `oxgate_pylon_1e` ([study-oxgate_pylon_current.jpg](study-oxgate_pylon_current.jpg)), measured elevation & verge sightline plan ([study-oxgate_pylon_drawing.svg](study-oxgate_pylon_drawing.svg)), verified `.py` and `.tscn` data across the 18-sign family.
- **Missing:** Live Godot runtime drive-by check of all `18` strip pads (`1e`–`9w`) to confirm no third-row `"SPACE AVAILABLE"` panel dips into verge tree crowns.
