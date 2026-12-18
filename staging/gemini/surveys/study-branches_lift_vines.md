# Reserve Survey — `study-branches_lift_vines`

- **Work key**: `study-branches_lift_vines` (Reserve index row 92)
- **Live anchor verified**: cell `62,-53` · block `base:branches_w1` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_w1.tscn`](../../mods/base/blocks/branches_w1.tscn) · node `LivingPiers` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 49.59, 0)`)
- **Model & source**: `mods/base/models/branches_lift_vines.glb` · [`art/branches_lift_vines.py`](../../art/branches_lift_vines.py) (lines 1–65) · git blob `6dd6ab0bfa5725b67758a698f4a2a6c3419f3319`
- **Mesh footprint**: `3,960,216 B` · `58,560` triangles (`WestLiftVines` `57,984` tris / 10 materials + `solid-colonly` `576` tris strictly on the `48` green planter boxes only — vines and overhead canopy non-solid) · bounds `108.931 × 105.665 × 59.576 m`
- **Reuse & references**: `1` live instance (`branches_w1.tscn`, furnishing all 4 twin-lift lobbies × 12 floors = `48` living pier walls); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_lift_vines_current.jpg) · [measured drawing](study-branches_lift_vines_drawing.svg)
- **Verdict**: `keep` (clean botanical pier planters and oak trellises centered strictly between twin lift doors across all 12 West 1 floors, framing overhead vine lintels at `y = 3.36 m` while keeping both lift doors and call buttons wide open)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: On every floor (`0..11`, `STOREY = 5.08 m` pitch) of `branches_w1`, each of the four twin-lift lobbies has lift door axes at `z = ±2.65 m` flanking a `3.72 m`-wide center pier (`z = -1.86..+1.86 m`). `branches_lift_vines` mounts a compact **`2.66 m`-wide × `0.35 m`-deep** green-and-brass planter box (`z = -1.33..+1.33 m`, `y = 0.035..0.746 m`) projecting only **`0.38 m` (`38 cm`)** proud of the lift wall, leaving **`0.53 m` clear margin** on each side of the planter before the pier corners (`±1.86 m`) so both lift call buttons and both lift doorways remain 100% unobstructed. Above the pier, twin vertical oak trellis rails (`z = ±1.42 m`) carry a `7.46 m`-wide green/brass vine header spanning across both lift door heads at **`y = 3.36..3.52 m`** (`+1.61 m` clear above a `1.75 m` walker's head).
- **Sightlines on both sides at `1.65 m` eye height**: Standing in the `~5.0 m`-wide lift lobby facing the living wall (`study-branches_lift_vines_current.jpg` panel 1), the `0.38 m` slim botanical projection keeps both left and right lift portals, indicators, and gallery views along `±Z` completely clear while giving every floor its own uniquely seeded asymmetrical vine silhouette (`rng = Random(54400 + floor*5 + 2*side + end)`).

## One thing worth keeping

- **Non-repeating living lift lobbies with disciplined clearance**: Seeding distinct branch forks, foliage clusters, and blossoms on all `48` twin-lift piers while keeping solid collision strictly inside the `0.35 × 2.66 m` center planter box gives West 1 floor-by-floor visual identity without narrowing lift access by a single centimetre.

## Matching in-game check (Godot)

- Teleport to cell `62,-53` (`branches_w1`), step into any twin-lift lobby (`x = ±54, z = ±49`, floors 1–12) at `1.65 m` eye height to confirm the `0.35 m`-deep green/brass planter clears both call points and doors cleanly and the overhead vine lintel clears `3.36 m` above floor.

## Missing evidence

- No live Godot in-engine screenshot of `branches_w1` (showing `LivingPiers` seated flush against the twin lift shaft doors and call buttons) was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_lift_vines.glb`, `art/branches_lift_vines.py`, and `mods/base/blocks/branches_w1.tscn`.
