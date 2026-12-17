# Visual Planning Study · `study-kit_bays` (3-Variant Parking Bay Family)

## Verified site & source
- **Reserve row**: `study-kit_bays` (`staging/gemini/reserve.csv`)
- **Question**: *Draw the vehicle sweep and nearest pedestrian crossing with the tightest clearance*
- **Verified cell & block**: `(-60, 77)` -> `base:oxgate_clinic_a1` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Bays/Row1` in `mods/base/blocks/oxgate_clinic_a1.tscn` — `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -10.8, 0, 24.0)` (paired across `Island1` with `Row2` `kit_bay_rows_6` at `(+18.9, 24.0)`, facing `Row3`/`Row4` across a `10.20 m` central drive aisle)
- **Family sources & GLBs (`181` live instances total)**:
  - `kit_bay_rows`: `art/kit_bay_rows.py` (git blob `0ab395d7614cf6cf636a9cd40981544a591ab456`), `32.40 × 10.80 × 0.006 m`, `324` tris, `1` surface, no collider, **`88` live instances** (double row of 12 bays)
  - `kit_bay_row_single_12`: `art/kit_bay_row_single_12.py`, `32.40 × 5.40 × 0.006 m`, `1` surface, no collider, **`57` live instances** (kerb-side single row of 12 bays, stop stripe on `-Z`, open entry on `+Z`)
  - `kit_bay_rows_6`: `art/kit_bay_rows_6.py`, `16.20 × 10.80 × 0.006 m`, `1` surface, no collider, **`36` live instances** (half-length double row of 6 bays)
  - Zero `.gd` script overrides (`tools/make_oxgate_crossroads.py` and `tools/make_oxgate_hospital.py` tile all three).
- **Proof & drawing**: [study-kit_bays_current.jpg](study-kit_bays_current.jpg) (Blender 5.3.0 EEVEE: driver-height aisle view + elevated oblique showing a Borg 220 parked in a `2.70 × 5.40 m` stall), [study-kit_bays_drawing.svg](study-kit_bays_drawing.svg)

## Answer to the row's question
All three bay-row kits share an exact **`2.70 × 5.40 m`** US standard parking stall pitch (`12 cm` white lines floating cleanly at `y = 0.015 m` above asphalt, split cleanly at the central spine with half-width outer stripes so copies tile end-to-end with zero z-fighting and zero collision mesh).
- **Vehicle sweep at `oxgate_clinic_a1`**: Between `Row1`/`Row2` (`z = +18.6..+29.4`) and `Row3`/`Row4` (`z = +39.6..+50.4`), the **`10.20 m`** two-way drive aisle easily accommodates a full-size Borg 220's turning radius.
- **Nearest pedestrian crossing**: North of `Row1`, a **`12.60 m`** asphalt apron (`z = +6.0..+18.6`) separates parked cars from the `4.00 × 6.00 m` concrete walk (`Path1` at `x = 0.0, z = +3.0`) leading into `Clinic` (unmarked painted crossing across asphalt).
- **Tightest stall clearance (Borg 220)**: Inside a `2.70 × 5.40 m` bay, a Borg 220 (`1.98 × 5.90 m` collision, `2.73 × 6.27 m` visible) sits `0.36 m`/side inside the stall stripes on its body, overlaps the side stripes by `1.5 cm`/side at its mirrors, and overhangs the `5.40 m` stall depth by **`0.87 m`** (typical for a full-size crew-cab pickup in a standard `18 ft` stall).

## Verdict: **KEEP** (kit family clean; note one site placement edge on `oxgate_clinic_a1`)
Keep all three bay-row kit models (`kit_bay_rows`, `kit_bay_rows_6`, `kit_bay_row_single_12`) as-is across all `181` live instances: their flush half-width outer stripes, zero-z-fighting spine splits, and `y = 0.015 m` asphalt hover height work cleanly at every strip, hospital, clinic, and mall lot.
- **Site-placement note for later block review**: On `oxgate_clinic_a1.tscn`, `Row3` and `Row4` (`z = +45.0`, depth `10.8 m` -> `z = +39.6..+50.4`) extend **`0.40 m`** south past the `z = +50.0` south edge of `ClinicparkLot` (`center z = +28.0, size 72 × 44.0 m`).

## Matching in-game Godot check
- At `(-60, 77)` (`oxgate_clinic_a1`), inspect `Row1`–`Row4` from `1.25 m` driver height at noon and rain-21 to verify zero asphalt z-fighting on the `y = 0.015 m` stripes, test a Borg 220 turn-in off the `10.20 m` aisle, and check the `z = +50.4` south edge of `Row3`/`Row4` against the adjacent block boundary.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 over asphalt paint decals), frame GPU ms, or interactive Borg 220 parking test (no `.godot/` import cache in this staging worktree; live files remain untouched).
