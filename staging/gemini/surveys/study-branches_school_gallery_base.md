# Reserve Survey — `study-branches_school_gallery_base`

- **Work key**: `study-branches_school_gallery_base` (Reserve index row 99)
- **Live anchor verified**: cell `62,-51` · block `base:branches_w2` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_w2.tscn`](../../mods/base/blocks/branches_w2.tscn) · node `Galleries` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 49.59, 0)`)
- **Model & source**: `mods/base/models/branches_school_gallery_base.glb` · [`art/branches_homes.py`](../../art/branches_homes.py) (invoked via `art/branches_joins.py:96` `gallery(school=True, tall=True)`) · git blob `6c3faae888be026c55a5450fbc7a0a86f12c0a6a`
- **Mesh footprint**: `725,688 B` · `13,260` triangles (`WestGallery` `12,432` tris / 13 materials + `solid-colonly` `828` tris covering deck slabs, stair openings, walnut/timber slat facades, and courtyard balustrades) · bounds `169.22 × 120.00 × 20.19 m`
- **Reuse & references**: `1` live instance (`branches_w2.tscn`, school-wing variant of `branches_gallery_base`); audited for zero panel overlap by `tools/panel_overlap.py:3`; zero GDScript node-name references.
- **Proofs**: [current view](study-branches_school_gallery_base_current.jpg) · [measured drawing](study-branches_school_gallery_base_drawing.svg)
- **Verdict**: `keep` (clean `169.2 × 120.0 m` multi-level courtyard gallery base adapting the Branches perimeter frame for the West 2 school court with crisp timber-slatted facades, open corner stair wells, and `0.00 m` threshold joins)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Sectional connection**: Mounted at `y = 49.59 m` world on `branches_w2.tscn`, `branches_school_gallery_base` builds the base perimeter decks (`169.22 × 120.00 m`, spanning `20.19 m` vertically across four `5.08 m` floor intervals, `H = 3.80 m` clear ceiling per level) framing the central open-sky courtyard directly above and beside the West 2 school wing (`branches_school` at `z = -90 m`). Open corner vertical-circulation cutouts connect smoothly to the estate stair/lift cores, while the courtyard-facing inner gallery promenade runs continuously around all four sides behind a `1.12 m` guarded edge.
- **Next-level visibility at eye height**: Standing at `1.65 m` eye height on any floor's open courtyard gallery (`study-branches_school_gallery_base_current.jpg` right panel), the `1.12 m` parapet sits `0.53 m` below eye level, opening panoramic diagonal sightlines across the `~90 × 80 m` sunlit court to the timber-slatted facades opposite, the school lawn below, and the stepped `branches_school_r1` ring rising `+5.08 m` directly overhead.

## One thing worth keeping

- **Courtyard daylight & zero-overlap school-wing adaptation**: Reusing the exact `169.22 × 120.00 m` Branches module while opening the north school court and dressing ground-level facades in warm vertical timber slats (`WestGallery`, verified overlap-free by `tools/panel_overlap.py`) integrates civic school life seamlessly into the residential terrace stack.

## Matching in-game check (Godot)

- Teleport to cell `62,-51` (`branches_w2`), walk around the second-level courtyard gallery (`y = 54.67 m` world) at `1.65 m` eye height to confirm flush stair-well transitions, clean slatted timber facades with zero z-fighting, and open diagonal sightlines to the school court below and `Gallery2` (`branches_school_r1`) above.

## Missing evidence

- No live Godot in-engine screenshot of `branches_w2` combining `Galleries`, `Services`, and `Gallery2` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_school_gallery_base.glb`, `art/branches_homes.py`, and `mods/base/blocks/branches_w2.tscn`.
