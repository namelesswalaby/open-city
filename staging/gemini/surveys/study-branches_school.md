# Reserve Survey — `study-branches_school`

- **Work key**: `study-branches_school` (Reserve index row 98)
- **Live anchor verified**: cell `62,-51` · block `base:branches_w2` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_w2.tscn`](../../mods/base/blocks/branches_w2.tscn) · node `Services` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 49.59, -90)`)
- **Model & source**: `mods/base/models/branches_school.glb` · [`art/branches_school.py`](../../art/branches_school.py) / [`art/branches_banks.py`](../../art/branches_banks.py) (lines 13–144, `link(school=True)`) · git blob `551637804ef11c8ab06e36580ba536276d84b926`
- **Mesh footprint**: `501,096 B` · `8,860` triangles (`GardenSchool` `8,236` tris / 20 materials + `solid-colonly` `624` tris covering deck slabs, bearing walls, `CAFE`/`GROCER`/`CLINIC`/`SCHOOL` walls & glazing with `4.0 m` open doorways, and 3 lawn tree trunks) · bounds `169.20 × 84.287 × 23.07 m`
- **Reuse & references**: `1` live instance (`branches_w2.tscn`); companion overlap test referenced in `tools/panel_overlap.py:3`; zero GDScript node-name references.
- **Proofs**: [current view](study-branches_school_current.jpg) · [measured drawing](study-branches_school_drawing.svg)
- **Verdict**: `keep` (cohesive civic hub pairing `CLINIC`, `SCHOOL`, `CAFE`, and `GROCER` walk-in wings around an `8.0 m` wayfinding arcade and a landscaped asymmetric school lawn with crisp backlit signage and `4.0 × 2.85 m` open portals)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Sectional connection**: Mounted at `y = 49.59 m` world (`z = -90 m`) spanning between West 1 and West 2, `branches_school` integrates four civic destinations on one continuous `3.80 m`-tall deck (`x = -84.6..+84.6 m, z = -30..+50.8 m`): `CAFE` and `GROCER` on the west (`x = -53..-4`), a walk-in `CLINIC` (`x = +4..+53, z = -25..+4`, approached via an inlaid `1.80 m`-wide warm oak floor strip directly to its `4.00 × 2.85 m` open doorway at `z = -11`), and the `SCHOOL` (`x = +4..+53, z = +4..+25`, approached via a `1.70 m`-wide blue-tile path opening onto its `4.00 × 2.85 m` glazed south facade facing a landscaped asymmetric green lawn `z = +34.55..+50.8 m` with shrubs and three spreading trees).
- **Next-level visibility at eye height**: Walking along the oak-and-tile floor runners at `1.65 m` eye height (`study-branches_school_current.jpg` both panels), every `4.0 × 2.85 m` entrance and bold backlit fascia sign (`CLINIC`, `SCHOOL` at `y = 3.32 m`) reads cleanly without overlap; stepping south past `z = +25 m` onto the open school lawn breaks out from beneath the `H = 3.80 m` deck soffit directly into open sky, revealing the stepped `branches_school_gallery_base` and `branches_school_r1` terraces rising `+5.08 m` above the sunlit court.

## One thing worth keeping

- **Colour-coded floor wayfinding & crisp civic portals**: Guiding walkers with distinct inlaid floor runners (warm oak straight into `CLINIC`, cool tile out to `SCHOOL` and its open courtyard lawn) paired with crisp stroke signage (`y = 3.32 m`) and flush `12 mm` brass sills gives West 2 an intuitive, welcoming civic heart.

## Matching in-game check (Godot)

- Teleport to cell `62,-51` (`branches_w2`), walk north into the `z = -90` civic link at `y = 49.59 m` (`1.65 m` eye height) to follow the oak strip to `CLINIC` (`x = 4, z = -11`) and the blue-tile strip out to `SCHOOL` (`x = 10, z = +25`) and the sunlit lawn beyond.

## Missing evidence

- No live Godot in-engine screenshot of `branches_w2` combining `GardenSchool` with the surrounding `WestGallery` courtyard was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_school.glb`, `art/branches_banks.py`, and `mods/base/blocks/branches_w2.tscn`.
