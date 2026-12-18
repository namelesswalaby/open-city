# Reserve Survey — `study-branches_arrival`

- **Work key**: `study-branches_arrival` (Reserve index row 83)
- **Live anchor verified**: cell `64,-52` · block `base:branches_north` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_north.tscn`](../../mods/base/blocks/branches_north.tscn) · node `Landings` (`transform = Transform3D(1,0,0,0,1,0,0,0,1,0,0.000,0)`)
- **Model & source**: `mods/base/models/branches_arrival.glb` · [`art/branches_arrival.py`](../../art/branches_arrival.py) (lines 1–77) · git blob `59410175404aea42f683fa0865a19c0ed9144bd4`
- **Mesh footprint**: `133,388 B` · `2,240` triangles (`GardenLandings` `2,096` tris / 7 materials + `solid-colonly` `144` tris covering the four oak/walnut bench seats, backrests, and jamb relief panels) · bounds `124.42 × 11.94 × 1.88 m`
- **Reuse & references**: `2` live instances (`branches_north.tscn`, `branches_south.tscn`, each furnishing all 4 garden-floor lift approaches at `x = ±58 m, z = ±4.5 m`); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_arrival_current.jpg) · [measured drawing](study-branches_arrival_drawing.svg)
- **Verdict**: `keep` (finely crafted oak-and-walnut waiting benches with brass foot collars paired with bronze twin-leaf wayfinding plaques and glowing round lift-timer dials at every garden-floor lift vestibule)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Sectional connection**: On the garden floor of `branches_north` and `branches_south`, `branches_arrival` furnishes all four timed-lift landings centered around the `x = ±58.0 m, z = ±4.5 m` lift shafts. Each landing pairs a `2.46 m`-wide oak-slatted walnut waiting bench (`0.46 m` seat height, `1.19 m` brass-capped slatted backrest, set `2.35 m` behind the central through-walk's brass floor line at `z = ±5.35..±5.96 m`) with twin brass-framed green jamb plaques (`y = 0.87..1.88 m`) carrying sculpted bronze twin-leaf reliefs and a round illuminated lift-timer dial (`r = 0.133 m` brass bezel, centered at `y = 1.10 m`).
- **Next-level visibility at eye height**: Standing at `1.65 m` eye height on the `6.00 m` through-walk or seated on the `0.46 m` oak bench (`~1.15 m` seated eye height), the `1.19 m` bench backrest sits clear below standing eye level while the `y = 0.87..1.88 m` twin-leaf bronze plaque and luminous lift dial align directly across human eye and hand height, signalling the vertical lift connection up to the estate and lounge decks above without cluttering the `3.0+ m` vestibule clearance.

## One thing worth keeping

- **Human-scale joinery & tactile wayfinding**: Combining slatted oak benches with brass-collared recessed walnut legs (`art/branches_arrival.py:21-32`) and closed 3D bronze twin-leaf reliefs + glowing round lift dials (`lines 36-68`) gives the Branches garden landings unmistakable civic warmth and vertical-circulation clarity.

## Matching in-game check (Godot)

- Teleport to cell `64,-52` (`branches_north`), walk along the garden-floor centre walk to `x = ±60 m, z = ±4.5 m` at `1.65 m` eye height to confirm all four oak benches sit cleanly on their brass-collared legs and the bronze leaf reliefs + glowing round lift dial read crisply on both approach and lift jamb.

## Missing evidence

- No live Godot in-engine screenshot of `branches_north` showing `branches_arrival` seated against `branches_walk` and the lift shaft walls was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_arrival.glb`, `art/branches_arrival.py`, and `mods/base/blocks/branches_north.tscn`.
