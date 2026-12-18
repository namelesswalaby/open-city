# Reserve visual planning study: `mrmc_sign`

## Verified placement & source
- **Reserve row:** `#126` · `study-mrmc_sign`
- **Anchor:** cell `-65,1` (`mods/base/maps/region.json` → `base:mrmc_j2`, `turn 0`), node `Sign1` in [mrmc_j2.tscn](../../../mods/base/blocks/mrmc_j2.tscn)
- **Scene transform:** `Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, 40.0, 0.0, 26.0)` (stands at the east campus entrance; local `+Z` and `-Z` sign faces look east `+X` and west `-X` along the approach road)
- **Source script:** [art/mrmc.py](../../../art/mrmc.py#L478-L490) (blob `f302daab`)
- **Reuse:** `1` live instance (`mrmc_j2.tscn`); referenced by `tools/make_mrmc.py:63`.
- **Measured mesh (`mods/base/models/mrmc_sign.glb`):** `2,604` triangles (`2,580` seen, `24` `solid-colonly`), `147,060` bytes, bounds `6.60 × 4.00 × 1.20 m` (`X × Y × Z`).

## Question answered
> *Mark the first point the correct turn is legible and identify any obstruction.*

- **First legibility distance:** At `3.60 m` tall (`0.78 m` capital height for `"MRMC"`, `0.90 m` emblem diameter, amber base stripe at `y = 0.55 m`), the east-facing (`+Z`) front face reads crisply from `~60–80 m` down the approach road before the MRMC gate turn-in.
- **Obstruction / defect on rear face:** While the plinth sits cleanly on `y = 0.00 m` with no external obstruction in the model, the **west-facing (`-Z`) back face is illegible at its right end** because the `"MRMC"` lettering collides directly on top of the circle-M emblem.

## Demonstrated problem (`survey-done`)
**On the `-Z` rear face, `"MRMC"` overlaps directly through the circular M logo** ([art/mrmc.py](../../../art/mrmc.py#L484-L488)):
- Inside `for s_ in (1, -1):`, line 486 places `mark(g, m, (-1.8, 2.6, z), (0, s_), 0.9, depth=0.02)` at a **hardcoded `x = -1.8 m` on both faces** instead of `-s_ * 1.8`, while line 487 flips `"MRMC"` to `x = s_ * 0.9 m`.
- On the rear (`s_ = -1`) face, `"MRMC"` is centered at `x = -0.90 m` and extends rightward (toward `-X`) right across `x = -1.80 m`, colliding straight through the `0.90 m` amber-ringed M emblem so the final `"C"` merges into the circle-M as an illegible tangle — clearly visible in [study-mrmc_sign_current.jpg](study-mrmc_sign_current.jpg) (right panel).

## Godot in-game check
Walk or drive out past `Sign1` in cell `-65,1` (`mrmc_j2`) and view the west-facing (`-Z` local) side of the navy entrance monolith at `1.65 m` eye height: confirm `"MRMC"` collides squarely through the circular M logo while the front (`+Z`) face is cleanly spaced.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-mrmc_sign_current.jpg](study-mrmc_sign_current.jpg)), measured front vs rear elevation drawing ([study-mrmc_sign_drawing.svg](study-mrmc_sign_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime sightline check from the east approach road in cell `-65,1` (surrounding kerb/gate foliage clearance untested in engine).
