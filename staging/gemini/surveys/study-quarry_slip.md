# Reserve visual planning study: `quarry_slip`

## Verified placement & source
- **Reserve row:** `#150` · `study-quarry_slip`
- **Anchor:** cell `76,55` (`mods/base/maps/region.json` → `base:quarry_slip`, `turn 0`), node `Slip` in [quarry_slip.tscn](../../../mods/base/blocks/quarry_slip.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0, -30.0)` (runs south `+Z` from `z = -30.0` at the top bench down a `1 in 10` slope into the flooded Sump)
- **Source script:** [art/quarry_pit.py](../../../art/quarry_pit.py#L303-L319) (blob `534f2f88`)
- **Reuse:** `1` live instance (`quarry_slip.tscn`); referenced by `tools/make_quarry_pit.py`, `tools/model_audit.py:54`, `tools/quarry_pit.gd`.
- **Measured mesh (`mods/base/models/quarry_slip.glb`):** `612` triangles (drawn only; `solid_name=None` — rides `6 cm` proud of the map's underlying solid ramp terrain per `tools/model_audit.py:54`), `34,916` bytes, bounds `8.60 × 5.754 × 55.025 m` (`X × Y × Z`, falling from `y = +0.16` at `z = 0` to `y = -5.44 m` at `z = 55.0`).

## Question answered
> *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance.*

- **Vehicle sweep:** `8.00 m`-wide clear concrete ramp (`x = -4.00..+4.00 m`) descending `55.0 m` at `1 in 10` (`-5.50 m` vertical fall) between `0.30 m`-wide raised edge kerbs (`x = ±4.15 m`, `0.25 m` tall), with `18` transverse concrete grip grooves across the dry upper `27.0 m` (`z = 1.5..27.0`). Easily accommodates `2.50 m` quarry tippers and boat trailers with `> 2.75 m` margin per side.
- **Pedestrian crossing & tightest clearance:** Pedestrians walk along either kerb edge (`8.00 m` clear between kerbs, unobstructed overhead) down to the Sump waterline where `DrownedLorry` sits half-submerged; no narrow pinch points exist along the `55 m` run.

## Worth keeping (`keep`)
Clean, purposeful terrain-draped concrete slipway: alternating `5.0 m` expansion-joint slab tones, raised side kerbs, and dry-zone grip ribs follow the exact `1 in 10` map ramp (`y = +0.06 - 0.1z`) without duplicating solid physics ([study-quarry_slip_current.jpg](study-quarry_slip_current.jpg)).

## Godot in-game check
Walk and drive down `Slip` from the top bench into the Sump water in cell `76,55` (`quarry_slip`): confirm the drawn concrete slab tracks `6 cm` above the solid map ramp without terrain poking through or z-fighting along all `55 m`.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-quarry_slip_current.jpg](study-quarry_slip_current.jpg)), measured `55 m` slipway plan & `1 in 10` profile ([study-quarry_slip_drawing.svg](study-quarry_slip_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture verifying the `6 cm` offset over the terrain ramp and waterline transition into the Sump in cell `76,55`.
