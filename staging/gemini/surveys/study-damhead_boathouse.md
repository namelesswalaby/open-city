# Reserve Survey — `study-damhead_boathouse`

- **Work key**: `study-damhead_boathouse` (Reserve index row 106)
- **Live anchor verified**: cell `65,-55` · block `base:damhead_boathouse` (`region.json` turn `0`) · scene [`mods/base/blocks/damhead_boathouse.tscn`](../../mods/base/blocks/damhead_boathouse.tscn) · node `Boathouse/Lamps/Shed` (`Boathouse` at `Vector3(22, 0, 19)`, `rotation = (0, π, 0)`, stood at `height = 30.65 m` via `stand_at.gd`)
- **Model & source**: `mods/base/models/damhead_boathouse.glb` · [`art/damhead_boathouse.py`](../../art/damhead_boathouse.py) · git blob `847b54602104cbf79f8b91e6e19a1a284515f304`
- **Mesh footprint**: `236,228 B` · `4,160` triangles (`damhead_boathouse` `3,476` tris / 15 materials + `solid-colonly` `684` tris covering stone plinth, twin-gabled timber shed walls with open lakeside boat-bay and landward pedestrian portals, interior boat racks, and timber landing jetty) · bounds `9.40 × 29.39 × 11.47 m`
- **Reuse & references**: `1` live instance (`damhead_boathouse.tscn`, placed by `tools/make_region.py:353`, lit by `Launch` & `Repair` `OmniLight3D` lamps); zero GDScript node-name mutations.
- **Proofs**: [current view](study-damhead_boathouse_current.jpg) · [measured drawing](study-damhead_boathouse_drawing.svg)
- **Verdict**: `keep` (clean twin-gabled timber lakeside boathouse on a grounded stone base with sheltered landward entry, wide open slipway doors revealing racked rowing shells, and a bollard-lined timber launch jetty)

## Direct answer to the Reserve question

> *Trace the address from the street to the threshold and identify the first sign of habitation.*

- **Street-to-threshold trace**: On `damhead_boathouse.tscn`, painted stone-gravel approach paths (`2.2 m` wide, `damhead_boathouse.tscn:12`) lead north off the lane to the landward (`+Z` world / `-Z` model) gable end of `Boathouse` `(22, 30.65, 19)`. A walker arrives directly at the sheltered open side-gable entry door (`study-damhead_boathouse_current.jpg` right panel — dark-green timber leaf swung cleanly open beside a pitched weather hood), stepping straight through into the paired repair and launch bays (`9.40 m` twin-gable frontage, illuminated by warm `Launch` and `Repair` interior `OmniLight3D` fixtures) and out through the wide twin-leaf green boat doors onto the projecting bollard-lined timber rowing jetty (`29.39 m` total run into the reservoir).
- **First sign of habitation**: From `20+ m` along both the lakeside and landward approaches, the swung-open green timber entry and boat-bay doors, multi-pane timber windows lit warmly inside, racked rowing shells visible through the open launch bay, and the mooring bollards marching down the weathered timber jetty immediately announce an active working rowing club landing.

## One thing worth keeping

- **Unified shore-to-water twin-gable working architecture**: Grounding the twin-gable timber boathouse on a continuous stone base plinth, swinging both landward entry and lakeside boat doors open cleanly to reveal interior boat racks, and extending a bollard-edged timber launch jetty straight out over the water makes Damhead's rowing landing immediately readable and inviting from both path and lake.

## Matching in-game check (Godot)

- Teleport to cell `65,-55` (`damhead_boathouse`), follow the `2.2 m` painted path north to `Boathouse` `(22, 30.65, 19)` at `1.65 m` eye height, enter through the sheltered open gable doorway, walk past the interior racks, and step out through the open boat-bay doors onto the bollard-lined jetty to verify zero threshold snags and water-level alignment.

## Missing evidence

- No live Godot in-engine screenshot of `damhead_boathouse` (showing the stone plinth meeting the sloped shoreline and jetty meeting reservoir water level at `y = 30.65 m`) was captured in this pass; note also that `art/damhead_boathouse.py` contains non-UTF-8 bytes so source inspection relied on its built glTF mesh (`4,160` tris, `9.40 × 29.39 × 11.47 m`), Blender 5.3.0 EEVEE renders, and `mods/base/blocks/damhead_boathouse.tscn`.
