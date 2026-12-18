# Reserve Survey — `study-branches_waiting`

- **Work key**: `study-branches_waiting` (Reserve index row 102)
- **Live anchor verified**: cell `62,-53` · block `base:branches_w1` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_w1.tscn`](../../mods/base/blocks/branches_w1.tscn) · node `Waiting` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 34.35, 0)`)
- **Model & source**: `mods/base/models/branches_waiting.glb` · [`art/branches_waiting.py`](../../art/branches_waiting.py) (lines 1–53) · git blob `e6358f22a8edd71af728f6d1e8a204dd80c525af`
- **Mesh footprint**: `174,020 B` · `3,056` triangles (`PlatformSeating` `2,564` tris / 7 materials + `solid-colonly` `492` tris covering all 20 seat bases/backrests and the four brass-capped trolley-bay dividers) · bounds `9.045 × 99.708 × 1.02 m`
- **Reuse & references**: `1` live instance (`branches_w1.tscn`, furnishing the `y = 34.35 m` transit platform with five 4-seat rows + bag shelves and three open luggage-trolley bays); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_waiting_current.jpg) · [measured drawing](study-branches_waiting_drawing.svg)
- **Verdict**: `keep` (exquisitely detailed platform furniture: five 4-seat cushioned green/walnut/oak-armrest benches with central bag shelves and three `1.12 m`-clear brass-railed trolley return bays keeping sightlines open below `1.02 m`)

## Direct answer to the Reserve question

> *Trace one actual connection in section and check how the next level is visible at eye height.*

- **Sectional connection**: Mounted on the West 1 transit platform deck at `y = 34.35 m` world (`-15.24 m` directly below the `y = 49.59 m` garden deck above), `branches_waiting` aligns five `3.62 m`-long four-seat waiting rows along `x = 39.51..40.21 m` (`z = -35, -10, +9, +30, +61 m`, facing west toward the transit track) and places a three-bay luggage-trolley return dock `4.70 m` behind the seating line (`x = 44.85..48.55 m, z = -29.72..-28.42 m`, three `1.12 m`-clear open bays with pale-tile floor guides and `0.807 m`-tall brass-capped green divider rails). This preserves a clean **`4.65 m` wide platform concourse** between the seating backs (`x = 40.21`) and the trolley dock (`x = 44.85`) and **`15–27 m` open longitudinal gaps** between consecutive bench rows.
- **Next-level visibility at eye height**: Because the walnut-and-brass bench backrests peak at **`1.02 m`** (`0.63 m` below `1.65 m` eye height) and the trolley dividers top out at **`0.807 m`**, passengers standing or seated (`~1.15 m` seated eye height) keep completely clear sightlines along the full `100 m` transit platform toward approaching trains and up toward the elevated escalators/lifts climbing to the `y = 49.59 m` garden concourse overhead.

## One thing worth keeping

- **Bespoke transit civic furniture craft**: Detailing individual cushioned seats, oak armrests, central `0.69 m` luggage shelves, brass-collared pedestal legs, and brass-capped trolley return bays at `3,056` triangles makes West 1's transit platform feel tangibly designed for daily commuters rather than generic boxes.

## Matching in-game check (Godot)

- Teleport to cell `62,-53` (`branches_w1`), descend to the transit platform (`y = 34.35 m, x ≈ 40`) and walk along `Waiting` (`z = -35..+61`) past the trolley bays (`x = 45..48.5, z = -29`) at `1.65 m` eye height to confirm flush `y = 0.00` base seating, `4.65 m` clear concourse width, and open sightlines across the platform.

## Missing evidence

- No live Godot in-engine screenshot of `branches_w1`'s transit platform (showing `Waiting` beside the train track and parked trolley props) was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_waiting.glb`, `art/branches_waiting.py`, and `mods/base/blocks/branches_w1.tscn`.
