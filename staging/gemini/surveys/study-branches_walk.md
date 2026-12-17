# Reserve Survey — `study-branches_walk`

- **Work key**: `study-branches_walk` (Reserve index row 54)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `Walk1` (`transform = Transform3D(1,0,0,0,1,0,0,0,1,0,0.000,0)`)
- **Model & source**: `mods/base/models/branches_walk.glb` · [`art/branches_span.py`](../../art/branches_span.py) (`promenade()`, lines 140–182) · git blob `0675aa70f44f895ce7392dc01fb42f5706ac1f64`
- **Mesh footprint**: `210,740 B` · `3,792` triangles (`SharedWalk` `3,060` tris / 7 materials + `solid-colonly` `732` tris) · bounds `288.00 × 60.00 × 5.63 m`
- **Reuse & references**: `12` live instances (`6` stacked bridge decks in `branches_north.tscn` and `6` in `branches_south.tscn`); referenced by `tools/make_branches.py` & `tools/make_branches_spans.py`; zero GDScript node-name references.
- **Proofs**: [current view](study-branches_walk_current.jpg) · [measured drawing](study-branches_walk_drawing.svg)
- **Verdict**: `keep` (crisp `6.0 m` central river promenade, brass wayfinding lines, clean shaft cutouts, and exact `5.08 m` deck stack)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: The central through-promenade spans the full `288.0 m` bridge length (`x = -144..+144`) at a uniform clear walking width of **`5.80 m`** between the paired brass floor strips (`z = ±2.90..±3.00`, full stone walk `z = -6..+6` between north and south residential/lounge walls, pinching smoothly to `6.00 m` clear around the four `3.0 × 3.0 m` vertical estate lift-shaft cutouts at `x = ±58, z = ±4.5` where `z = -3..+3` stays unobstructed). Ceiling clearance is full storey height `H ≈ 4.10 m` under paired recessed linear lamps every `6.0 m`.
- **Sightlines on both sides**: Walking along the centreline at `1.65 m` eye height (`study-branches_walk_current.jpg`, left panel), both north and south sides open symmetrically onto: (1) the `4.0 m`-wide `RIVER LOUNGE` portals centered at `x = 0` looking straight through to the River Wend and opposite arch, (2) the `2.10 m` private foyer and `1.26 m` service entries of `branches_c` / `branches_c_east`, and (3) `1.18 m`-high brass-capped clear glass balustrades along `z = ±30` between `x = -31..+31` (`2.0 m` return gaps at `x = ±32.5` and `±83`).

## One thing worth keeping

- **No double-slab z-fighting & continuous `6.0 m` bypass past all four shafts (`art/branches_span.py:140-182`)**: Stopping the structural soffit slab at `y = -0.13` beneath the adjacent homes while giving only the promenade and interstitial links the `-0.13..0.00` stone finish eliminates coplanar slab flicker across a `288 m` span, while keeping `z = -3..+3` completely uninterrupted past the four `x = ±58` lift-shaft cutouts.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), walk from `x = -144` to `x = +144` along `Walk1` (`z = 0`) at `1.65 m` eye height, verify smooth collision past the `x = ±58` shaft cutouts and `0.00 m` flush seam into `Up1Lounge`, `Up1EastEstate`, and `Up1WestEstate`.

## Missing evidence

- No live Godot in-engine screenshot of `branches_north` promenade was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_walk.glb`, `art/branches_span.py`, and `mods/base/blocks/branches_north.tscn`.
