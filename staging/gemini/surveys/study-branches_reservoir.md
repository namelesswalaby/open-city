# Reserve Survey — `study-branches_reservoir`

- **Work key**: `study-branches_reservoir` (Reserve index row 95)
- **Live anchor verified**: cell `62,-53` · block `base:branches_w1` (`region.json` turn `0`) · scene [`mods/base/blocks/branches_w1.tscn`](../../mods/base/blocks/branches_w1.tscn) · node `LakeWalk` (`transform = Transform3D(0.985528318, 0, -0.169510871, 0, 1, 0, 0.169510871, 0, 0.985528318, 51.34046309262911, 0, -146.89606669632693)`)
- **Model & source**: `mods/base/models/branches_reservoir.glb` · [`art/branches_shore.py`](../../art/branches_shore.py) (lines 1–77) · git blob `6d4f761980b1cad65a4357de8de11d881e6f0fae`
- **Mesh footprint**: `534,364 B` · `7,944` triangles (`ReservoirTurn` `7,440` tris / 12 materials + `solid-colonly` `504` tris covering the curving stone promenade deck, retaining wall, full `1.10 m` reservoir guardrail, and six bank-side tree trunks) · bounds `95.00 × 19.368 × 6.493 m`
- **Reuse & references**: `1` live instance (`branches_w1.tscn`, connecting the station ramp to Damhead's west apron along the reservoir rim); zero GDScript node-name references.
- **Proofs**: [current view](study-branches_reservoir_current.jpg) · [measured drawing](study-branches_reservoir_drawing.svg)
- **Verdict**: `keep` (graceful `95 m` curving lakeside promenade widened at two scenic lookouts with brass-capped green guardrails, illuminated lamp bollards, flush wayfinding bands, and bank-side trees planted cleanly off the walk)

## Direct answer to the Reserve question

> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs. path edge**: Running `95.0 m` along the `19`-station surveyed reservoir rim (`y ≈ 34.0–35.0 m` world, `art/branches_shore.py:14-18`), `branches_reservoir` reads from the upper bank road as a curving pale-stone ribbon framed on the water side by a continuous `1.08 m`-tall green-and-brass parapet punctuated by six `1.25 m` green-capped lamp posts (`stations 3, 6, 8, 11, 14, 16`) and backed on the landward side by six irregular low spreading trees and shrubs (`stations 4, 5, 10, 11, 13, 15`, offset `3.65 m` inland). Along the path edge at `1.65 m` eye height (`study-branches_reservoir_current.jpg` right panel), the walkway provides a minimum **`4.00 m` clear tread** (`-2.00..+2.00 m`) flaring smoothly outward to **`5.60 m` and `5.90 m` at two scenic reservoir lookouts** (`stations 4–6` and `9–11`), edged by flush `12 mm` tile/green coping and dual `10 mm` brass wayfinding margins.
- **Measured ground contact**: Every deck segment extends downward with a **`2.60 m`-deep solid stone retaining wall** (`bot = -2.60 m` below deck grade, line 45), and every tree shrub mound extends `-2.35 m` down into the bank slope (line 67) so neither deck nor planting floats anywhere along the sloping reservoir shore.

## One thing worth keeping

- **Integrated scenic lookouts & deep slope retention**: Widening the `4.0 m` rim walk into two `5.6–5.9 m` stepped lookouts where walkers can pause out of the pedestrian stream — guarded by a continuous solid `1.10 m` brass-capped rail with six lamp posts and seated on a `2.60 m` retaining skirt — creates one of the most finely resolved waterfront walks in the city.

## Matching in-game check (Godot)

- Teleport to cell `62,-53` (`branches_w1`), walk north onto `LakeWalk` `(51.3, 34.5, -146.9)` between the station ramp and Damhead's west apron at `1.65 m` eye height to confirm smooth crossfall entry, `4.0–5.9 m` lookout width, flush `2.60 m` retaining skirt contact, and clear views over the `1.08 m` brass handrail.

## Missing evidence

- No live Godot in-engine screenshot of `LakeWalk` against the reservoir slope was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/branches_reservoir.glb`, `art/branches_shore.py`, and `mods/base/blocks/branches_w1.tscn`.
