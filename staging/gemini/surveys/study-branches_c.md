# Reserve Survey — `study-branches_c`

- **Work key**: `study-branches_c` (Reserve index row 45)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `Up1EastEstate` (`transform = Transform3D(-1,0,0,0,1,0,0,0,-1,82,0.000,-6)`)
- **Model & source**: `mods/base/models/branches_c.glb` · [`art/branches_span.py`](../../art/branches_span.py) · git blob `0675aa70f44f895ce7392dc01fb42f5706ac1f64`
- **Mesh footprint**: `252,748 B` · `4,512` triangles (`SpanEstate` `3,408` tris / 12 materials + `solid-colonly` `1,104` tris) · bounds `48.216 × 24.09 × 5.08 m`
- **Reuse & references**: `24` live instances across `mods/base/blocks/branches_north.tscn` (`12`) and `branches_south.tscn` (`12`), paired with `24` mirrored `branches_c_east` spans; zero GDScript node-name references.
- **Proofs**: [current view](study-branches_c_current.jpg) · [measured drawing](study-branches_c_drawing.svg)
- **Verdict**: `keep` (exact `5.08 m` deck-to-deck stack, clean gallery-to-terrace sightline, disciplined foyer/service separation)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Connection in section (`branches_north.tscn` · `Up1EastEstate`)**: `Up1EastEstate` connects its north gallery wall (`local z = 0..0.14`) directly onto the `6.0 m` shared bridge promenade (`branches_walk` at `z = 0`). Entering from the gallery at `y = 0.00` over the `9 mm` flush brass threshold (`x = 22.95..25.05`, `2.10 m` wide × `2.53 m` clear height under the brass head & walnut transom; plus a separate `1.26 m` wide service door at `x = 36.07..37.33`), a resident walks straight across `18.0 m` of oak-board interior and through six `2.20 m`-wide open glazing sliders onto the `48.0 × 6.0 m` stone river terrace (`z = 18..24`), bounded by a `1.12 m` clear-glass balustrade with a `30 mm` brass cap rail.
- **Next level visibility at eye height (`1.65 m`)**: Each floor stacks at exactly `STOREY = 5.08 m` (`-0.13..0.00` finish slab, `0..H` clear room, `H..4.95` structural soffit meeting the next storey's `-0.13` floor underside cleanly with zero gap). Standing on the `6.0 m` terrace (`local z = 21.12`), at `1.65 m` eye height (`+0.53 m` above the `1.12 m` brass cap rail), the cantilevered soffit of the level above frames the upper horizon (`+5.08 m` pitch) while clear glazing preserves an unobstructed sightline out over the River Wend and down toward the arch & adjacent spans.

## One thing worth keeping

- **Exact `5.08 m` modular stack & direct gallery-to-river sightline (`art/branches_span.py:15-82`)**: Driving interior partitions directly from the surveyed `branches_master_shells.svg` (`rooms-C`) yields a crisp `48 × 18 m` four-suite layout with independent foyer (`2.10 m`) and prep-kitchen service (`1.26 m`) entrances, flush `9 mm` brass thresholds, and a straight eye-level view from the shared promenade clear through the foyer to the `48 × 6 m` river terrace.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), walk along the `6 m` shared promenade to `Up1EastEstate`, step across the `2.10 m` brass foyer threshold (`1.65 m` eye height) out to the `48 × 6 m` river terrace, and confirm flush floor transitions (`0.00 m`), solid glass balustrade collision (`1.12 m`), and clean `5.08 m` soffit alignment with the storey above.

## Missing evidence

- No live Godot in-engine screenshot of `branches_north` or `branches_south` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_c.glb`, `art/branches_span.py`, and `mods/base/blocks/branches_north.tscn`.
