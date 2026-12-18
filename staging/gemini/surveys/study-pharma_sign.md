# Reserve visual planning study: `pharma_sign`

## Verified placement & source
- **Reserve row:** `#144` · `study-pharma_sign`
- **Anchor:** cell `-7,-81` (`mods/base/maps/region.json` → `base:wendwater_e1`, `turn 0`), node `Sign1` in [wendwater_e1.tscn](../../../mods/base/blocks/wendwater_e1.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -26.0, 0, 36.0)` (stands at the south campus entrance beside `Gatehouse1`, faces looking north `-Z` and south `+Z`)
- **Source script:** [art/pharma_works.py](../../../art/pharma_works.py#L294-L306) (blob `bf1c1289`)
- **Reuse:** `1` live instance (`wendwater_e1.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/pharma_sign.glb`):** `3,012` triangles (`2,988` seen, `24` `solid-colonly`), `167,684` bytes, bounds `5.60 × 3.80 × 1.20 m` (`X × Y × Z`).

## Question answered
> *Mark the first point the correct turn is legible and identify any obstruction.*

- **First legibility distance:** At `3.80 m` tall (`0.75 m` centered M emblem at `y = 2.85 m`, `0.45 m` capital height `"WENDWATER"` at `y = 1.65 m`, amber subtitle `"A MEGACORP COMPANY"` at `y = 1.05 m`, teal base stripe at `y = 0.50 m`), both `+Z` and `-Z` faces read cleanly from `~50–70 m` along the Wendwater gate approach.
- **Obstruction check:** The `5.60 × 0.40 × 1.20 m` concrete plinth grounds flush on `y = 0.00 m` with no geometric obstruction or text clash on either side.

## Worth keeping (`keep`)
Unlike `mrmc_sign` (`#126`), `pharma_sign` centers its emblem, primary wordmark, and subtitle vertically at `x = 0.0` so both front (`+Z`) and rear (`-Z`) faces read identically and cleanly with zero overlap and solid ground contact ([study-pharma_sign_current.jpg](study-pharma_sign_current.jpg)).

## Godot in-game check
Approach Wendwater's south gate (`-7,-81`, `wendwater_e1`) from both directions and check `Sign1` at `1.65 m` eye height: verify both faces read cleanly without shadow clipping from `Gatehouse1`.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-pharma_sign_current.jpg](study-pharma_sign_current.jpg)), measured front & rear elevation drawing ([study-pharma_sign_drawing.svg](study-pharma_sign_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime sightline check from the south campus road in cell `-7,-81`.
