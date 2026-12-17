# Reserve Survey — `study-ferry_walk`

- **Work key**: `study-ferry_walk` (Reserve index row 44)
- **Live anchor verified**: cell `-22,-26` · block `base:ferry_coldacre` (`region.json` turn `0`) · scene [`mods/base/blocks/ferry_coldacre.tscn`](../../mods/base/blocks/ferry_coldacre.tscn) · node `Walk1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, -0, 0, 1, -24.000, 2.100, 40.000)`)
- **Model & source**: `mods/base/models/ferry_walk.glb` · [`art/ferry_landing.py`](../../art/ferry_landing.py) · git blob `eabb67e32c739461d387cf7e509c513e782715ea`
- **Mesh footprint**: `36,276 B` · `600` triangles (`ferry_walk` `516` tris / 4 materials + `solid-colonly` `84` tris) · bounds `10.08 × 3.00 × 8.135 m` (`7.00 m` piles below deck + `1.10 m` rails above)
- **Reuse & references**: `25` live instances across 3 river landings (`ferry_yards.tscn` `12`, `ferry_meet.tscn` `7`, `ferry_coldacre.tscn` `6`); placed end-to-end by `tools/make_ferry.py:101`; zero GDScript node-name references.
- **Proofs**: [current view](study-ferry_walk_current.jpg) · [measured drawing](study-ferry_walk_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated coplanar deck/pile z-fighting defect across all 25 live walkway spans)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: The timber deck is `WALK_W = 3.00 m` wide (`z = -1.50..+1.50`), flanked by pale two-bar railings at `z = ±1.45` (`0.08 × 0.08 m` posts every `2.00 m`, `0.06 m` invisible `solid-colonly` rail wall). Clear passage width between posts is **`2.82 m`** (`2.84 m` between solid rail colliders), comfortably passing two pedestrians abreast with open sky overhead.
- **Sightlines on both sides**: At `1.65 m` eye height on the elevated deck (`y = +2.10 m` in `ferry_coldacre.tscn`), the `1.10 m` top rail sits `0.55 m` below eye level and the open `0.48 m` gaps between mid rail (`y = 0.55 m`) and deck preserve clean, uninterrupted river and bank views on both north (`-z`) and south (`+z`) sides as the traveller walks out to the ferry stage.

## Demonstrated problem (one thing to fix)

- **Tarred pile tops rise to `y = 0.00` and z-fight through the top of the walking deck (`art/ferry_landing.py:102-108`)**: The timber deck slab spans `y = -0.30..0.00` (line 102) and the transverse cross-bearers sit cleanly below it at `y = -0.60..-0.30` (line 108). However, line 107 places all four `0.30 × 7.00 × 0.30 m` tarred piles at `y = -PILE_DOWN / 2 = -3.50`, putting every pile's top face at **`y = 0.00` — coplanar with the deck's walking surface** at `(x = 0.30, 5.30; z = ±1.30)`. In `study-ferry_walk_current.jpg` (close-up panel, right side), dark tarred `0.30 × 0.30 m` squares visibly punch and z-fight through the brown deck planks on every `10 m` span across all 25 live instances (the same formula repeats on `ferry_stage` at line 80).
- **Remedy (staged design note only)**: Stop each pile underneath the cross-bearers (`y = -7.00..-0.30`, i.e., height `PILE_DOWN - 0.30` centered at `-(PILE_DOWN + 0.30) / 2`) in `art/ferry_landing.py:107` (and `line 80` on `ferry_stage`) so piles support the deck from underneath with zero coplanar bleed on the walkway planks.

## Matching in-game check (Godot)

- Teleport to cell `-22,-26` (`ferry_coldacre`), walk out along `Walk1`–`Walk6` (`y = 2.10 m`) looking down at the deck near the rails (`0.30 m` and `5.30 m` along each `10 m` span) to observe the dark `0.30 × 0.30 m` pile-top squares flickering through the timber deck planks.

## Missing evidence

- No live Godot in-engine screenshot of the Wend ferry landings was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/ferry_walk.glb`, `art/ferry_landing.py`, and `mods/base/blocks/ferry_coldacre.tscn`.
