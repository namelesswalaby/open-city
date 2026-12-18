# Reserve Survey — `study-branches_path_e`

- **Work key**: `study-branches_path_e` (Reserve index row 93)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `EastRiverWalk` (`transform = Transform3D(1,0,0,0,1,0,0,0,1,142,-49.590,0)`)
- **Model & source**: `mods/base/models/branches_path_e.glb` · [`art/branches_paths.py`](../../art/branches_paths.py) (lines 1–80) · git blob `d6a85b527a3fabf86abfd1c96c5fa77e8de7425c`
- **Mesh footprint**: `754,272 B` · `13,920` triangles (`RiverWalkE` `11,136` tris / 3 materials + `solid-colonly` `2,784` tris covering all 232 stone deck segments) · bounds `114.71 × 643.017 × 4.968 m`
- **Reuse & references**: `1` live instance (`branches_north.tscn`, running `643 m` north–south along the east riverbank beneath both the north and south crossings); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_path_e_current.jpg) · [measured drawing](study-branches_path_e_drawing.svg)
- **Verdict**: `keep` (continuous `4.0 m`-wide stone riverbank promenade surveyed at `233` terrain stations with `1.35 m` retaining skirts, flush tile edge bands, transverse expansion joints, and gentle five-interval shore tie-ins)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: Across all `232` surveyed intervals (`643.0 m` total length running beneath both Branches river arches), `branches_path_e` maintains a uniform, unobstructed **`4.00 m` clear stone walking width** (`-2.00..+2.00 m` cross-section, `3.64 m` pale stone tread framed by `0.18 m` green-tile coping strips on both edges at `±1.91 m`, `0.012 m` high, plus `26 mm` transverse expansion veins). Both ends ease smoothly down onto existing riverbank grade over five survey stations while the midsection carries a level crossfall backed by a `1.35 m`-deep solid stone retaining skirt so zero edge ever floats above bank terrain.
- **Sightlines on both sides at `1.65 m` eye height**: With zero opaque side walls or parapets obstructing eye level along the east riverbank, a walker strolling at `1.65 m` eye height has completely open views west (`-X`) across the `320 m` river channel beneath both parabolic Branches arches and east (`+X`) up the landscaped bank embankment toward the elevated estate galleries.

## One thing worth keeping

- **Terrain-surveyed continuous riverbank ribbon**: Sampling `233` in-game ground heights (`staging/chatgpt/branches_walk_heights.csv`), flattening crossfall through the midsection over a `1.35 m` solid retaining skirt, and blending both ends gently into natural bank grade over 5 stations keeps `643 m` of waterfront path walkably smooth and solidly grounded.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), descend to the east riverbank walk (`x ≈ +142, y ≈ +4` world) and stroll north–south under both arches at `1.65 m` eye height to confirm uniform `4.0 m` stone width, flush tile edging, grounded retaining skirt, and smooth end tie-ins.

## Missing evidence

- No live Godot in-engine screenshot of `EastRiverWalk` against the east riverbank terrain mesh was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_path_e.glb`, `art/branches_paths.py`, and `mods/base/blocks/branches_north.tscn`.
