# Reserve visual planning study: `pump_house`

## Verified placement & source
- **Reserve row:** `#145` · `study-pump_house`
- **Anchor:** cell `76,55` (`mods/base/maps/region.json` → `base:quarry_slip`, `turn 0`), node `PumpHouse` in [quarry_slip.tscn](../../../mods/base/blocks/quarry_slip.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -22.0, 0, -25.0)` (west bank above the Sump; `+Z` door and `24 m` discharge pipe run south down into the quarry Sump)
- **Source script:** [art/quarry_pit.py](../../../art/quarry_pit.py#L276-L299) (blob `534f2f88`)
- **Reuse:** `1` live instance (`quarry_slip.tscn`); referenced by `tools/make_quarry_pit.py:331`.
- **Measured mesh (`mods/base/models/pump_house.glb`):** `396` triangles (`252` seen, `144` `solid-colonly`), `26,512` bytes, bounds `6.50 × 10.387 × 30.958 m` (`X × Y × Z`).

## Question answered
> *Trace the address from the street to the threshold and identify the first sign of habitation.*

- **Approach to threshold:** From the quarry slipway top (`76,55`), a worker walks west onto the `6.00 × 1.20 m` concrete front apron (`y = 0.00..0.10 m`, `z = +2.0..+3.2 m`) directly in front of the shut `1.00 × 2.10 m` dark-green pump-house door (`x = -1.20, z = +1.88`) and boarded `1.20 × 1.20 m` window (`x = +1.40`).
- **First sign of habitation / industrial use:** The `0.45 m`-square rusted steel discharge pipe emerging directly from the `+Z` brick face at `x = +1.80, y = 0.50 m` and running `24.0 m` south across six grounded concrete pipe saddles (`y = 0.00..0.30 m`) before plunging `6.0 m` down into the flooded Sump.

## Worth keeping (`keep`)
Compact, atmospheric industrial utility hut: crisp red-brick `6.0 × 4.0 m` shell with slate gable roof (`4.80 m` peak), grounded concrete apron, cleanly seated pipe saddles along the `24 m` pipe run, and zero floating geometry ([study-pump_house_current.jpg](study-pump_house_current.jpg)).

## Godot in-game check
Stand beside `PumpHouse` on the north bench of `quarry_slip` (`76,55`) at `1.65 m` eye height: verify all six concrete pipe saddles sit on the bench surface and that the `6.0 m` downturned pipe tip dips cleanly below the Sump water plane.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-pump_house_current.jpg](study-pump_house_current.jpg)), measured hut & pipe-run plan + profile ([study-pump_house_drawing.svg](study-pump_house_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of the downturned pipe tip entering the Sump water in cell `76,55`.
