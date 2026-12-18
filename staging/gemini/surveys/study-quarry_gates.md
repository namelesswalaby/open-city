# Reserve visual planning study: `quarry_gates`

## Verified placement & source
- **Reserve row:** `#147` · `study-quarry_gates`
- **Anchor:** cell `74,54` (`mods/base/maps/region.json` → `base:quarry_gate`, `turn 0`), node `Gates` in [quarry_gate.tscn](../../../mods/base/blocks/quarry_gate.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -46.0, 0, 44.0)` (haul-road entrance at west boundary of `quarry_gate`; road runs east–west along `X` through the `11.0 m` gap)
- **Source script:** [art/quarry_works.py](../../../art/quarry_works.py#L130-L161) (blob `278e18d9`)
- **Reuse:** `1` live instance (`quarry_gate.tscn`); referenced by `tools/make_quarry_works.py:281`.
- **Measured mesh (`mods/base/models/quarry_gates.glb`):** `1,440` triangles (`1,356` seen, `84` `solid-colonly`), `83,432` bytes, bounds `8.095 × 3.11 × 16.10 m` (`X × Y × Z`).

## Question answered
> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage:** `11.00 m` clear width between the inner faces of the two `0.60 × 3.00 × 0.60 m` concrete gate posts (`z = -5.50..+5.50 m`), unobstructed overhead (open sky), easily clearing wide quarry tipper lorries (`2.50 m`) and pedestrians (`0.70 m`).
- **Traveller sightlines on both sides:** Approaching from the west (`-X`), the blank banded quarry board (`(-2.5, 0..2.6, -8.5)`) stands clear north of the north post; both yellow chain-link leaves (`5.20 m` long) are swung open `90°` eastward into the works (`x = +0.30..+5.50`) and remain transparent through their diagonal wire mesh so the weighbridge and haul road read clearly on both sides.

## Demonstrated problem (`survey-done`)
**Both `5.20 m` swung-open chain-link gate leaves float detached `15 cm` outside the concrete posts and `20 cm` off the ground with zero hinges** ([art/quarry_works.py](../../../art/quarry_works.py#L139-L152)):
- The concrete gate posts occupy `z = ±5.50..±6.10 m` (`x = -0.30..+0.30 m`), while lines 144–150 place each open gate leaf at `zl = ±6.25 m` (`z = ±6.215..±6.285 m`), `x = +0.30..+5.50 m`, `y = 0.20..2.40 m`.
- Neither leaf touches its concrete post (separated by a **`11.5–15 cm` lateral gap** with **zero hinge straps or pins**) nor touches the ground (`20 cm` clearance underneath), leaving both `5.20 m` steel-framed mesh gates visibly hovering in mid-air beside the posts in [study-quarry_gates_current.jpg](study-quarry_gates_current.jpg) (right panel).

## Godot in-game check
Walk up to the south concrete gate post of `Gates` in cell `74,54` (`quarry_gate`) at `1.65 m` eye height: look along the `z = +6.10..+6.25` seam between the concrete post and the yellow gate frame to confirm the leaf floats completely unhinged `20 cm` above ground.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-quarry_gates_current.jpg](study-quarry_gates_current.jpg)), measured gateway plan & hinge-gap detail ([study-quarry_gates_drawing.svg](study-quarry_gates_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of `Gates` tie-in to adjacent `quarry_fence` segments in cell `74,54`.
