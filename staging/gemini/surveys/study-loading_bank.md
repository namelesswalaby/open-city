# Reserve visual planning study: `loading_bank`

## Verified placement & source
- **Reserve row:** `#121` · `study-loading_bank`
- **Anchor:** cell `74,53` (`mods/base/maps/region.json` → `base:quarry_crusher`, `turn 0`), node `LoadingBank` in [quarry_crusher.tscn](../../../mods/base/blocks/quarry_crusher.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 28.0, 0, 0.0)` (east side of the crusher yard; track runs north–south along `Z` with bank on the west `-X` side)
- **Source script:** [art/quarry_works.py](../../../art/quarry_works.py#L325-L348) (blob `278e18d9`)
- **Reuse:** `1` live instance (`quarry_crusher.tscn`); referenced by `tools/make_quarry_works.py:291` and `tools/model_audit.py:161`.
- **Measured mesh (`mods/base/models/loading_bank.glb`):** `1,092` triangles (`1,020` seen, `72` `solid-colonly`), `63,940` bytes, bounds `6.30 × 1.20 × 60.00 m` (`X × Y × Z`).

## Question answered
> *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance.*

- **Vehicle sweep:** `60.00 m` standard-gauge rail siding (`1.435 m` gauge on `2.40 m` timber sleepers and `3.20 m` stone ballast bed, `z = -30.0..+30.0`, closed at the north end by a `2.40 × 1.20 m` yellow buffer stop). A `2.30 m`-wide `stone_wagon` sweeps `x = -1.15..+1.15 m`, leaving a `0.55 m` clearance gap to the vertical loading-bank face at `x = -1.70 m` (`BANK` runs `x = -4.70..-1.70, z = -29.0..-7.0, y = 0..1.10 m`).
- **Pedestrian crossing & tightest clearance:** Pedestrians cross the open ballast track freely anywhere along `z = -7.0..+30.0` (rail heads rise only `0.18 m` above grade, non-solid) and climb the `2.60 m`-wide four-step concrete stair (`0.275 m` risers, `0.35 m` treads, `z = -7.0..-5.6`) onto the `1.10 m` high, `3.00 m`-wide bank top. Tightest horizontal clearance is the `0.55 m` pinch between a parked wagon (`x = -1.15`) and the concrete bank edge (`x = -1.70`) — narrower than the `0.70 m` player shoulder width, so players must walk on top of the bank or on the open `+X` side of the track.

## Worth keeping (`keep`)
Clean, previously mended quarry siding: the four south-end bank steps now descend cleanly to `y = 0.00 m` flush with the bank face (fixing the old Windows 343 floating-step issue noted in source), the yellow edge stripe and north buffer read crisply, and the rail/sleeper/ballast layering grounds solidly across all `60 m` ([study-loading_bank_current.jpg](study-loading_bank_current.jpg)).

## Godot in-game check
Walk up the four south concrete steps of `LoadingBank` in cell `74,53` (`quarry_crusher`) and along the yellow safety edge beside `Wagon1`: verify smooth stair climbing onto the `1.10 m` deck and check the `0.55 m` wagon-to-platform gap.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-loading_bank_current.jpg](study-loading_bank_current.jpg)), measured plan & cross-section ([study-loading_bank_drawing.svg](study-loading_bank_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime verification of stair climbability (`0.275 m` risers) and wagon clearance in cell `74,53`.
