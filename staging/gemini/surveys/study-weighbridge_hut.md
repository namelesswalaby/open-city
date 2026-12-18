# Reserve Survey — `study-weighbridge_hut`

- **Work key**: `study-weighbridge_hut` (Reserve index row 89)
- **Live anchor verified**: cell `60,46` · block `base:old_pit_track` (`region.json` turn `0`) · scene [`mods/base/blocks/old_pit_track.tscn`](../../mods/base/blocks/old_pit_track.tscn) · node `Hut` (`transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -30.0, 0, 41.0)`)
- **Model & source**: `mods/base/models/weighbridge_hut.glb` · [`art/quarry_works.py`](../../art/quarry_works.py) (lines 184–209) · git blob `278e18d9648746407ae54b212e01690eac36ad06`
- **Mesh footprint**: `28,548 B` · `432` triangles (`weighbridge_hut` `240` tris / 7 materials + `solid-colonly` `192` tris covering all four brick walls, recessed glass panes, shut door, and roof slab) · bounds `4.50 × 3.50 × 3.00 m`
- **Reuse & references**: `2` live instances (`old_pit_track.tscn` at `(-30, 0, 41)` facing north onto the dirt oval; `quarry_gate.tscn` at `(-24, 0, 37)` facing south onto `Weighbridge`); built by `tools/make_old_pit.py:51` and `tools/make_quarry_works.py:281`; zero GDScript node-name references.
- **Proofs**: [current view](study-weighbridge_hut_current.jpg) · [measured drawing](study-weighbridge_hut_drawing.svg)
- **Verdict**: `keep` (crisp `4.0 × 3.0 × 2.8 m` brick weigh-clerk's hut with deeply recessed front and west windows, concrete sill, shut timber door, flat overhanging roof, and yellow company frieze; grounded cleanly at `y = 0.00`)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**:
  - On the Reserve anchor `old_pit_track.tscn`, `Hut` stands rotated `180°` at `(-30.0, 0, 41.0)` along the south spectator edge (`x = -32.25..-27.75 m, z = +41.0..+44.5 m`). The tightest clearance beside the hut is **`3.25 m` clear** between its east wall (`x = -27.75 m`) and `HutBarrel1` (`x = -24.5, z = +44.0`), while **`9.5 m`+ open grass** separates the front weigh-window (`z = +41.0`) from the south edge of the dirt track start line (`StartCone2` at `z = +31.5`).
  - On its companion site `quarry_gate.tscn`, `Hut` stands at `(-24.0, 0, 37.0)` facing south toward `Weighbridge` (`-24.0, 0, 41.5`, width `3.40 m` + `0.20 m` kerbs -> north edge `z = +39.60 m`), forming a **`2.60 m` clear foot corridor** (`z = +37.0..+39.6 m`) between the front sill and the scale deck.
- **Sightlines on both sides at `1.65 m` eye height**: Approaching either side of the `3.00 m`-tall hut, the walker sees directly into the deeply recessed `1.80 × 1.10 m` front window (`y = 1.00..2.10 m`, cleanly spanning `1.65 m` eye height) and `1.00 × 1.00 m` west side window (`y = 1.00..2.00 m`) straight through the translucent glazing to the opposite side and the clerk's interior desk (`y = 0.85 m`).

## One thing worth keeping

- **Deep brick reveals & honest quarry-office detail**: Cutting true `0.25 m`-thick brick wall reveals around both windows and the recessed shut timber door, adding a projecting concrete sill and flat roof overhang (`±0.25 m`), and furnishing the interior desk behind see-through glazing gives both `old_pit_track` and `quarry_gate` a grounded, believable trackside office at `432` triangles.

## Matching in-game check (Godot)

- Teleport to cell `60,46` (`old_pit_track`), walk around `Hut` `(-30, 0, 41)` past `Bench1` `(-18, 0.45, 37)` and `HutBarrel1` `(-24.5, 0.5, 44)` at `1.65 m` eye height to confirm flush `y = 0.00` brick contact, clear sightlines through both windows, and `3.25 m` side clearance.

## Missing evidence

- No live Godot in-engine screenshot of `old_pit_track` or `quarry_gate` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/weighbridge_hut.glb`, `art/quarry_works.py`, and `mods/base/blocks/old_pit_track.tscn`.
