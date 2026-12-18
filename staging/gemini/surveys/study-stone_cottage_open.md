# Reserve Survey — `study-stone_cottage_open`

- **Work key**: `study-stone_cottage_open` (Reserve index row 66)
- **Live anchor verified**: cell `70,54` · block `base:stone_row` (`region.json` turn `2`) · scene [`mods/base/blocks/stone_row.tscn`](../../mods/base/blocks/stone_row.tscn) · node `Cottage3` (`transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -22.0, 0, -34.0)`)
- **Model & source**: `mods/base/models/stone_cottage_open.glb` · [`art/stone_row.py`](../../art/stone_row.py) (lines 50–133) · git blob `b7535482652b23f5adfa14daeb88f4e0ad84524e`
- **Mesh footprint**: `68,980 B` · `1,116` triangles (`stone_cottage_open` `684` tris / 12 materials + `solid-colonly` `432` tris) · bounds `6.40 × 7.15 × 8.67 m`
- **Reuse & references**: `1` live instance (`Cottage3` in `stone_row.tscn`, the third cottage from the west walked into while the other 11 terraced cottages use `stone_cottage`); built by `tools/make_stone_row.py:20,138`; zero GDScript node-name references.
- **Proofs**: [current view](study-stone_cottage_open_current.jpg) · [measured drawing](study-stone_cottage_open_drawing.svg)
- **Verdict**: `keep` (walk-in terrace cottage with true `0.50 m` stone reveal, open swung-back door leaf, beamed kitchen-living room, range, and table)

## Direct answer to the Reserve question

> *Trace the address from the street to the threshold and identify the first sign of habitation.*

- **Address trace (`stone_row.tscn` · `Cottage3`)**: Set seamlessly into the `6.00 m`-pitched stone terrace row, `Cottage3` invites entry across its low `0.08 m` dressed-stone doorstep (`1.30 × 0.40 m`, `z = 0.00..+0.40`) straight through the open **`1.00 m` wide × `2.10 m` tall** stone doorway (`x = -1.40`, `0.50 m` thick front wall, `0.94 m` clear past the dark-green door leaf swung flush back against the interior west jamb at `z = -0.50..-1.45`) onto the `0.04 m` timber floorboards (`5.00 × 5.50 m` clear interior room, `2.60 m` beamed ceiling).
- **First sign of habitation**: Approaching from the street at `1.65 m` eye height (`study-stone_cottage_open_current.jpg`, left panel), habitation is unmistakable before even stepping onto the stone threshold: the green front door stands invitingly open into a sunlit boarded room, revealing the timber table and stools, four dark ceiling beams, rear yard window/door, and the black iron range with brass rail inside the east chimney breast visible right through the front parlour sash.

## One thing worth keeping

- **True walk-in depth & collision-accurate open door leaf (`art/stone_row.py:91-124`)**: Matching `stone_cottage`'s exact `6.00 × 6.50 m` exterior shell while opening the front wall into a complete `5.0 × 5.5 m` kitchen-living room — with the open door leaf made solid where drawn (`item 218`), solid table & range, non-solid stools so walkers never snag, and `2.40 m` clear ceiling beam height — delivers strong street-to-interior continuity at `1,116` triangles.

## Matching in-game check (Godot)

- Teleport to cell `70,54` (`stone_row`), walk to `Cottage3` `(-22, 0, -34)`, step over the `0.08 m` stone step through the `0.94 m` clear open doorway (`1.65 m` eye height), walk around the solid wooden table (`-0.6, -3.6`) to inspect the black iron range and brass rail in the east breast, and confirm smooth collision on the swung-back door leaf and interior walls.

## Missing evidence

- No live Godot in-engine screenshot of `Cottage3` interior lighting was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/stone_cottage_open.glb`, `art/stone_row.py`, and `mods/base/blocks/stone_row.tscn`.
