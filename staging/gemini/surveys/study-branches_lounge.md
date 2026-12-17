# Reserve Survey — `study-branches_lounge`

- **Work key**: `study-branches_lounge` (Reserve index row 47)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `Up1Lounge` (`transform = Transform3D(-1,0,0,0,1,0,0,0,-1,0,0.000,-7)`)
- **Model & source**: `mods/base/models/branches_lounge.glb` · [`art/branches_span.py`](../../art/branches_span.py) (`lounge()`, lines 112–137; `art/branches_lounge.py` wrapper blob `4d6e74226478b1bf6d123ba97e827abb41cd94c3`, geometry in `art/branches_span.py` blob `0675aa70f44f895ce7392dc01fb42f5706ac1f64`)
- **Mesh footprint**: `141,332 B` · `2,496` triangles (`RiverLounge` `2,400` tris / 8 materials + `solid-colonly` `96` tris) · bounds `62.00 × 21.10 × 5.08 m`
- **Reuse & references**: `24` live instances across `mods/base/blocks/branches_north.tscn` (`12`) and `branches_south.tscn` (`12`), centered between `branches_c` and `branches_c_east` on every bridge deck; zero GDScript node-name references.
- **Proofs**: [current view](study-branches_lounge_current.jpg) · [measured drawing](study-branches_lounge_drawing.svg)
- **Verdict**: `survey-done` (clean `62 × 21 m` room & sightline, but `RIVER LOUNGE` header typography overflows the `4.00 m` fascia panel across all 24 decks)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Connection in section (`branches_north.tscn` · `Up1Lounge`)**: Centered on the `6.0 m` shared bridge walk (`z = 0`), the lounge opens through an unobstructed **`4.00 m` wide × `3.00 m` tall** portal (`x = -2.0..+2.0`, `y = 0.00..3.00`, zero threshold lip) into a column-free `62.0 × 21.0 m` oak-board hall (`x = -31..+31`, `z = 0..21`). Two parallel flush brass floor guide strips (`x = ±1.20 m`, `z = 0..19 m`) lead straight to the `2.0 m`-wide window promenade along the full-height river glazing (`z = 20.95..21.00`, mullions every `4.0 m`, brass sill/head rails).
- **Next level visibility at eye height (`1.65 m`)**: Each lounge stacks at `STOREY = 5.08 m` (`-0.13..0.00` floor meeting `H..4.95` structural soffit cleanly). Standing inside at `1.65 m` eye height (`z = 19.0..20.5`), the full-height clear glass wall (`0..H`) provides a continuous `62 m` panoramic view across the River Wend straight toward the opposite bridge span and the next levels stacked above and below the twin arches.

## Demonstrated problem (one thing to fix)

- **`RIVER LOUNGE` doorway lettering overflows the `4.00 m` green fascia panel (`art/branches_span.py:125-126`)**: The green lintel over the portal spans `x = -2.00..+2.00` (`4.000 m` wide). Line 126 paints `"RIVER LOUNGE"` at hardcoded `unit = 0.062, stroke = 0.04`: by `art/lib/strokes.py:60`, `wide("RIVER LOUNGE", 0.062) = (12 × 4 + 11 × 1.5) × 0.062 = 3.999 m` centre-to-centre, plus `0.02 m` half-stroke on each end = **`4.039 m`** total width. As seen clearly in `study-branches_lounge_current.jpg` (left panel), both outer letters (`R` and `E`) run flush off the green header edge with **`0 mm` side margin** and bury their outer edges into the white stone side walls across all `24` live lounges.
- **Remedy (staged design note only)**: Replace the hardcoded `0.062` unit in `art/branches_span.py:126` with `strokes.fit("RIVER LOUNGE", 3.4, 0.062)` (`unit ≈ 0.0527`, total width `3.44 m`) so the lettering sits centered with a crisp `0.28 m` green border on both sides.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), stand on the `6 m` shared promenade facing `Up1Lounge` (`0, 0, -7`) at `1.65 m` eye height, inspect the `R` and `E` of `RIVER LOUNGE` touching/clipping the stone edges of the `4.0 m` green fascia, then walk straight down the twin brass strips to the `62 m` river window wall.

## Missing evidence

- No live Godot in-engine screenshot of `branches_north` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_lounge.glb`, `art/branches_span.py`, `art/lib/strokes.py`, and `mods/base/blocks/branches_north.tscn`.
