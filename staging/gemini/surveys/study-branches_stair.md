# Reserve Survey — `study-branches_stair`

- **Work key**: `study-branches_stair` (Reserve index row 60)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `Up1WestStair` (`transform = Transform3D(-1,0,0,0,1,0,0,0,-1,-147,0.000,-6)`)
- **Model & source**: `mods/base/models/branches_stair.glb` · [`art/branches_span.py`](../../art/branches_span.py) (`stack()`, lines 219–273) · git blob `0675aa70f44f895ce7392dc01fb42f5706ac1f64`
- **Mesh footprint**: `334,936 B` · `6,084` triangles (`SharedStair` `5,556` tris / 6 materials + `solid-colonly` `528` tris) · bounds `8.00 × 12.00 × 31.16 m`
- **Reuse & references**: `8` live instances (`4` in `branches_north.tscn`, `4` in `branches_south.tscn`, flanking the crossing ends at `x = ±147`); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_stair_current.jpg) · [measured drawing](study-branches_stair_drawing.svg)
- **Verdict**: `keep` (generous `2.04 m` clear switchback flights, comfortable `159 mm` risers, under-flight head-strike guard wall, adjacent lift lobby)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: Across the `8.00 × 12.00 m` six-storey stair-and-lift stack (`30.48 m` rise on exact `5.08 m` deck pitch), the narrowest doorway is the shared lift portal (**`1.20 m` wide × `2.10 m` tall**, `x = 5.90..7.10, z = 3.69`), while every switchback stair flight gives **`2.04 m` clear width** between dual brass handrails (`2.20 m` tread width, `16` steps × `0.15875 m` rise × `0.281 m` tread = `29.5°` pitch, turning on a `4.60 × 2.48 m` mid-landing at `+2.54 m`).
- **Sightlines on both sides**: Stepping off `branches_walk` into the open `7.60 × 3.69 m` lobby (`study-branches_stair_current.jpg`, right panel) at `1.65 m` eye height, a traveller sees the brass-framed lift doorway clearly to the left (`x = 5.90..7.10`), the `1.16 m` green-and-brass guard wall centered ahead blocking head-strikes under the returning upper flight, and the bright slate-nosed stairs with continuous brass handrails rising cleanly on the right, while looking back out `z = 0` opens straight onto the river crossing deck.

## One thing worth keeping

- **Thoughtful human ergonomics & under-flight head-strike guard (`art/branches_span.py:219-273`)**: Combining a comfortable `159 mm` riser / `281 mm` going, `2.04 m` rail-to-rail passage, slate anti-slip nosings, continuous `0.94 m` brass handrails on posts, and a solid `1.16 m` guard wall closing off the low-headroom zone beneath the returning flight (`lines 269-271`) makes `branches_stair` one of the best-resolved vertical circulation assets in the repository.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), walk west to `Up1WestStair` `(-147, 0, -6)`, enter the open lobby at `1.65 m` eye height, climb all `10` switchback flights (`+25.40 m`) to Level 6 confirming smooth sloped-slab collision (`solid-colonly`), solid `1.16 m` guard walls at Level 1 & Level 6, and flush landing joins with every `branches_walk` deck.

## Missing evidence

- No live Godot in-engine screenshot of `Up1WestStair` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_stair.glb`, `art/branches_span.py`, and `mods/base/blocks/branches_north.tscn`.
