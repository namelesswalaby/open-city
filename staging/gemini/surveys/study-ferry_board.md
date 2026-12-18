# Reserve Survey — `study-ferry_board`

- **Work key**: `study-ferry_board` (Reserve index row 76)
- **Live anchor verified**: cell `-22,-26` · block `base:ferry_coldacre` (`region.json` turn `0`) · scene [`mods/base/blocks/ferry_coldacre.tscn`](../../mods/base/blocks/ferry_coldacre.tscn) · node `Board` (`transform = Transform3D(6.12323e-17, 0, 1, 0, 1, 0, -1, 0, 6.12323e-17, -26.800, 2.100, 33.000)`)
- **Model & source**: `mods/base/models/ferry_board.glb` · [`art/ferry_landing.py`](../../art/ferry_landing.py) (lines 136–153) · git blob `eabb67e32c739461d387cf7e509c513e782715ea`
- **Mesh footprint**: `15,340 B` · `204` triangles (`ferry_board` `180` tris / 5 materials + `solid-colonly` `24` tris on the two `0.10 × 2.45 × 0.10 m` posts) · bounds `2.10 × 0.50 × 2.55 m`
- **Reuse & references**: `3` live instances across `ferry_coldacre`, `ferry_meet`, and `ferry_yards`; placed by `tools/make_ferry.py:103,148` with companion `BoardWords` `Label3D`; zero GDScript node-name references.
- **Proofs**: [current view](study-ferry_board_current.jpg) · [measured drawing](study-ferry_board_drawing.svg)
- **Verdict**: `keep` (grounded two-post timetable kiosk at ideal eye height `1.15..2.25 m` under a clean overhanging felt weather cap, clearly legible from the berth and gangway)

## Direct answer to the Reserve question

> *Mark the first point the correct turn is legible and identify any obstruction.*

- **First point legible**: On `ferry_coldacre.tscn`, `Board` stands on the north wing of `Stage` (`x = -26.80, y = 2.10, z = +33.00`, `5.20 m` back from the `-X` berth edge and `7.00 m` north of the `3.0 m` gangway centerline), rotated `+90°` so its dark `1.60 × 1.10 m` timetable face and overhead `BoardWords` `Label3D` (`"WEND FERRY - COLDACRE / Coldacre > Yards > The Meet"`) look directly west (`-X`) toward boarding/alighting ferry passengers. The pale-framed schedule rows sit centered at `1.70 m` (`y = 1.15..2.25 m` above deck — right across `1.65 m` eye height), reading cleanly as a timetable from **`12–15 m` away** on the stage deck and resolving the `Label3D` stop sequence from **`~6–8 m`**.
- **Obstructions**: Zero physical obstructions between the berth edge (`x = -32.00`) and `Board` (`x = -26.80`, **`5.20 m` clear standing deck** in front; **`2.80 m` clear behind** to the back rail at `x = -24.00`). One minor layout note for the scene builder (`tools/make_ferry.py:148`): `BoardWords` sits at local `y = 2.42 m` right beneath the `y = 2.45 m` roof cap rather than centered inside the dark board (`y = 1.15..2.25 m`), though the `ferry_board` model itself is completely clean and properly grounded.

## One thing worth keeping

- **Eye-level sheltered timetable craft**: Centering the dark `1.60 × 1.10 m` board at `y = 1.70 m` between two grounded `0.10 m` steel posts (`solid-colonly`) topped by a `2.10 × 0.50 m` felt weather hood gives all three Wend ferry landings a crisp, human-scaled waiting-stage landmark at `204` triangles.

## Matching in-game check (Godot)

- Teleport to cell `-22,-26` (`ferry_coldacre`), walk out `Walk1`–`Walk6` onto `Stage` (`-24, 2.1, 40`) and turn north toward `Board` (`-26.8, 2.1, 33`) at `1.65 m` eye height to confirm the posts meet the deck cleanly, the schedule rows align at eye level, and `BoardWords` reads clearly without clipping the hood.

## Missing evidence

- No live Godot in-engine screenshot of `ferry_coldacre` (showing `BoardWords` `Label3D` in context) was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/ferry_board.glb`, `art/ferry_landing.py`, and `mods/base/blocks/ferry_coldacre.tscn`.
