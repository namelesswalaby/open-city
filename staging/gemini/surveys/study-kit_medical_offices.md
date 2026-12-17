# Visual Planning Study · `study-kit_medical_offices`

## Verified site & source
- **Reserve row**: `study-kit_medical_offices` (`staging/gemini/reserve.csv`)
- **Question**: *Compare the parking and street approaches*
- **Verified cell & block**: `(-63, 76)` -> `base:oxgate_medical_a1` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Offices1` in `mods/base/blocks/oxgate_medical_a1.tscn` — `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 5.0, 0, 21.0)` (80.00 m long axis runs East–West; **`+Z` street face** at block `z = +39.0` sits `2.00 m` north of `PavementSouth` at `z = +41.0` on Station Street; **`-Z` parking face** at block `z = +3.0` meets `Path1` `4.00 × 6.00 m` at `z = 0.0` linking directly to `MedparkLot` `z = -3.0..-39.0`)
- **Source & GLB**: `art/kit_medical_offices.py` (git blob `997c01cd189912c34d60d8126aeabaa66d7ce826`) -> `mods/base/models/kit_medical_offices.glb` (`239,128` bytes, `4,236` tris = `3,300` seen across `15` surfaces + `936` `solid-colonly`, bbox `80.26 × 36.26 × 9.65 m`)
- **Reuse & script references**: **`3` live instances** across `mods/base/blocks/oxgate_medical_a1.tscn`, `oxgate_medical_b1.tscn`, and `oxgate_medical_c1.tscn`. Zero `.gd` script overrides (`tools/make_oxgate_hospital.py` places all three).
- **Proof & drawing**: [study-kit_medical_offices_current.jpg](study-kit_medical_offices_current.jpg) (Blender 5.3.0 EEVEE: Station Street `+Z` driver approach `h=1.25 m` + `1.65 m` eye view straight through both symmetrical vestibules), [study-kit_medical_offices_drawing.svg](study-kit_medical_offices_drawing.svg)

## Answer to the row's question
On the site (`oxgate_medical_a1`), the **Station Street (`+Z`)** and **North Parking (`-Z`)** approaches serve very different traffic—a `2.00 m` setback off `PavementSouth` on Station Street versus a `4.00 × 6.00 m` walk (`Path1`) out of `MedparkLot`—yet the building itself is **100% symmetrical between both faces**. Each side provides an identical `13.00 m` wide, `1.60 m` deep white precast portico with 4 square piers (`4.56 m` clear central bay between inner piers at `x = ±2.50 m`), a `4.60 m` warm overhead lamp (`y = 3.92 m`), an identical blank `12.00 × 0.90 m` `sign_panel`, and open `2.60 × 2.50 m` double doors (`2.48 m` leaf-to-leaf clear) with a completely unobstructed `32.40 m` straight-through sightline across the central terrazzo lobby to the opposite doorway.

## Demonstrated problem (staged for later — do not edit live yet)
Two entry-contact details weaken what is meant to be an accessible, level medical clinic entrance across all `3` live instances:
1. **Unbeveled two-lip threshold (`6.4 cm` total rise)**: The outer concrete floor slab stops abruptly at `z = ±18.00` with a **`4.0 cm`** vertical drop (`FLOOR_Y = 0.04 m`), and the lobby terrazzo overlay starts abruptly at `z = ±16.20` (just `20 cm` inside the doorway) with an extra **`2.4 cm`** step (`y = 0.040..0.064 m`), leaving no beveled wheelchair apron at either the Station Street walk or `Path1` from the parking lot.
2. **Low-contrast bare precast jambs**: Both recessed `2.60 × 2.50 m` doorways and flanking `2.20 × 2.85 m` sidelights sit in bare white precast walls with no dark-bronze outer perimeter framing matching the ribbon windows, no door pull/push bars, and no dark walk-off mat.

## Matching in-game Godot check
- At `(-63, 76)` (`oxgate_medical_a1`), capture noon and rain-21 views approaching `Offices1` from both `PavementSouth` (`+Z`, Station St) and `MedparkLot` via `Path1` (`-Z`, North lot) at `1.65 m` eye level.
- Walk straight through from `MedparkLot` across `Path1`, through the `-Z` portico (`z = +3.0`), across the `32.4 m` central lobby, and out the `+Z` portico onto `PavementSouth` (`z = +41.0`) to verify step-up height and sightline continuity.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21), frame GPU ms, or interactive player walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
