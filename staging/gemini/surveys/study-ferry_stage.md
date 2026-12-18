# Reserve Survey — `study-ferry_stage`

- **Work key**: `study-ferry_stage` (Reserve index row 79)
- **Live anchor verified**: cell `-22,-26` · block `base:ferry_coldacre` (`region.json` turn `0`) · scene [`mods/base/blocks/ferry_coldacre.tscn`](../../mods/base/blocks/ferry_coldacre.tscn) · node `Stage` (`transform = Transform3D(1, 0, 0, 0, 1, 0, -0, 0, 1, -32.000, 2.100, 40.000)`)
- **Model & source**: `mods/base/models/ferry_stage.glb` · [`art/ferry_landing.py`](../../art/ferry_landing.py) (lines 42, 70–95) · git blob `eabb67e32c739461d387cf7e509c513e782715ea`
- **Mesh footprint**: `92,648 B` · `1,596` triangles (`ferry_stage` `1,296` tris / 8 materials + `solid-colonly` `300` tris covering deck, 15 piles, rubbing strake, 4 bollards, and 3-sided rails) · bounds `8.24 × 24.16 × 11.20 m`
- **Reuse & references**: `3` live instances across `ferry_coldacre`, `ferry_meet`, and `ferry_yards`; placed by `tools/make_ferry.py:98`; zero GDScript node-name references.
- **Proofs**: [current view](study-ferry_stage_current.jpg) · [measured drawing](study-ferry_stage_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated deck-surface z-fighting defect: all 15 tarred piles top out at exact `y = 0.00` coplanar with the timber deck surface across all 3 ferry landings)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: Walking onto the `8.00 × 24.00 m` timber landing stage from the landward gangway (`Walk1`), the traveller passes through the **`3.00 m` clear opening (`GAP = 3.0`)** in the east back rail (`z = -1.50..+1.50 m`, `x = 7.90 m`), stepping onto an unobstructed `8.00 m`-wide deck running `24.00 m` along the `-X` berth edge (guarded on the north, south, and back edges by `1.10 m`-tall painted timber rails, with four `0.44 m`-tall iron mooring bollards along `x = +0.45 m` leaving **`7.10 m` clear width** between the bollards and back rail).
- **Sightlines on both sides at `1.65 m` eye height**: The `1.10 m` rails sit `0.55 m` below `1.65 m` eye height, giving uninterrupted views across the open `-X` river berth to the approaching Wend ferry, south to `Shelter` (`z = +7.0`), north to `Board` (`z = -7.0`), and east back up the `60 m` gangway toward shore — while looking down along the deck immediately exposes the dark flickering pile-top squares bleeding through the timber planks.

## Demonstrated problem (one thing to fix)

- **All 15 tarred piles top out at exact `y = 0.00` coplanar with the timber deck surface (`art/ferry_landing.py:74,80`)**: Identical to `ferry_walk` (row 44), line 74 places the timber deck slab across `y = -0.40..0.00 m` (`center y = -0.20, height = 0.40`), while lines 78–80 place all `3 × 5 = 15` tarred `0.35 × 0.35 m` timber piles at `s.box((x, -PILE_DOWN / 2, z), (0.35, PILE_DOWN, 0.35), m["pile"], solid=True)` (`y = -7.00..0.00 m`). Because every pile top shares the exact `y = 0.00` plane with the top of the deck planks instead of terminating beneath the `-0.40 m` deck underside (or `-0.70 m` bearer soffit), dark square pile patches bleed and z-fight across the walking deck in both panels of `study-ferry_stage_current.jpg` across all `3` Wend ferry landings.
- **Remedy (staged design note only)**: In `art/ferry_landing.py:80`, cap all 15 piles cleanly at the deck/bearer underside (`top y = -0.40 m`, i.e., `center y = -(PILE_DOWN + 0.40) / 2, height = PILE_DOWN - 0.40`), eliminating all 15 coplanar deck-top z-fighting patches while keeping full `7.0 m` underwater embedment.

## Matching in-game check (Godot)

- Teleport to cell `-22,-26` (`ferry_coldacre`), walk out `Walk1`–`Walk6` onto `Stage` (`-32, 2.1, 40`) at `1.65 m` eye height and look down along the brown timber deck along `x = 0.3, 4.0, 7.7 m` to confirm the `15` dark `0.35 × 0.35 m` tarred pile tops bleeding/z-fighting through the walking planks.

## Missing evidence

- No live Godot in-engine screenshot of `ferry_coldacre` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/ferry_stage.glb`, `art/ferry_landing.py`, and `mods/base/blocks/ferry_coldacre.tscn`.
