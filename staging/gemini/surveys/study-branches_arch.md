# Reserve Survey — `study-branches_arch`

- **Work key**: `study-branches_arch` (Reserve index row 82)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `Arch` (`transform = Transform3D(1,0,0,0,1,0,0,0,1,0,0.000,0)` inside the elevated `y = 49.59 m` crossing frame)
- **Model & source**: `mods/base/models/branches_arch.glb` · [`art/branches_span.py`](../../art/branches_span.py) (lines 85–110) · git blob `0675aa70f44f895ce7392dc01fb42f5706ac1f64`
- **Mesh footprint**: `340,176 B` · `5,808` triangles (`RiverArch` `4,824` tris / 4 materials + `solid-colonly` `984` tris covering all 80 parabolic stone segments and twin `12 m` abutments) · bounds `354.38 × 60.25 × 47.91 m`
- **Reuse & references**: `2` live instances (`branches_north.tscn`, `branches_south.tscn`); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_arch_current.jpg) · [measured drawing](study-branches_arch_drawing.svg)
- **Verdict**: `keep` (clean `320 m` clear-span parabolic stone bridge arch skewed to match the river banks with continuous green-and-brass arch ribs and grounded `12 m` abutments)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: Below the `60.0 m`-deep (`z = -30..+30 m`) structural crossing slab (`y = -0.68 m` local / `48.91 m` world), `branches_arch` opens a monumental **`320.0 m` clear river span** (`x = -160..+160 m`) between its twin `12.0 m`-thick stone abutments (`|x| = 160..172 m`, descending `47.91 m` to `y = -48.59 m` local / `+1.00 m` above river datum). The parabolic stone intrados springs at `y = +9.00 m` above water (`-40.59 m` local) at the abutments and rises **`+32.00 m`** to **`y = +41.00 m` above water** (`-8.59 m` local) at mid-span, providing **`41.0 m` clear shipping headroom** at the center of the channel and `9.0 m` clearance right up to the bank-line springings.
- **Sightlines on both sides**: Looking out across the river from the lower bank promenade (`1.65 m` eye height) or aboard a vessel passing beneath the `60 m`-wide vault, the continuous `1.35 m` dark-green arch rib and `0.17 m` brass intrados band trace the skewed `9.76°` parabola cleanly from bank to bank without intermediate piers obstructing the water or opposite bank estates.

## One thing worth keeping

- **Bank-skewed monolithic stone arch geometry**: Shearing all 80 parabolic voussoir slabs (`4.0 m` steps across `320 m`) by `z * 0.173` (`9.76°`) aligns both abutments flush with the angled river banks while framing the entire `60 m` crossing in a continuous green-and-brass rib at `5,808` triangles.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), view `Arch` from the riverbank path below (`y ≈ 2–10 m`) looking north/south through the `320 m` vault to confirm clean bank-abutment contact, continuous green-and-brass arch ribs, and unobstructed river sightlines beneath the `41 m` crown.

## Missing evidence

- No live Godot in-engine screenshot of `branches_north` from water level was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_arch.glb`, `art/branches_span.py`, and `mods/base/blocks/branches_north.tscn`.
