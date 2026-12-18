# Reserve Survey — `study-ferry_shelter`

- **Work key**: `study-ferry_shelter` (Reserve index row 77)
- **Live anchor verified**: cell `-22,-26` · block `base:ferry_coldacre` (`region.json` turn `0`) · scene [`mods/base/blocks/ferry_coldacre.tscn`](../../mods/base/blocks/ferry_coldacre.tscn) · node `Shelter` (`transform = Transform3D(1, 0, 0, 0, 1, 0, -0, 0, 1, -27.400, 2.100, 47.000)`)
- **Model & source**: `mods/base/models/ferry_shelter.glb` · [`art/ferry_landing.py`](../../art/ferry_landing.py) (lines 44, 117–134) · git blob `eabb67e32c739461d387cf7e509c513e782715ea`
- **Mesh footprint**: `12,012 B` · `156` triangles (`ferry_shelter` `96` tris / 4 materials + `solid-colonly` `60` tris covering back wall, two side walls, sloped felt roof, and timber bench) · bounds `2.85 × 6.60 × 2.70 m`
- **Reuse & references**: `3` live instances across `ferry_coldacre`, `ferry_meet`, and `ferry_yards`; placed by `tools/make_ferry.py:102`; zero GDScript node-name references.
- **Proofs**: [current view](study-ferry_shelter_current.jpg) · [measured drawing](study-ferry_shelter_drawing.svg)
- **Verdict**: `survey-done` (one demonstrated roof-intersection defect: the flat `2.45 m`-tall back wall and rear side walls poke `0.10 m` straight up through the top of the sloped felt roof across all 3 ferry landings)

## Direct answer to the Reserve question

> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach & operating point**: On `ferry_coldacre.tscn`, `Shelter` stands on the south wing of `Stage` (`x = -27.40, y = 2.10, z = +47.00`, `4.60 m` back from the `-X` berth edge and `7.00 m` south of the gangway centerline), opening its full `5.84 m`-wide clear front (`z = -2.92..+2.92 m`) toward the river berth (`-X`). Inside, a `5.20 m`-long timber bench (`y = 0.42..0.48 m`, depth `0.45 m`) sits on three grounded iron legs along the rear wall (`x = 1.425..1.875 m`).
- **Tightest clearance at human height**: Standing inside ahead of the bench (`x = 0.00..1.425 m`), a passenger has **`1.425 m` clear standing depth** and **`2.31..2.52 m` overhead headroom** (`0.66..0.87 m` clear above `1.65 m` eye height). Behind the shelter (`x = -27.40 + 2.45 = -24.95 m`), **`0.95 m` clear deck** remains to the stage's east back rail (`x = -24.00 m`).

## Demonstrated problem (one thing to fix)

- **Flat `2.45 m` timber back and side walls poke `0.10 m` through the top of the sloped felt roof (`art/ferry_landing.py:121-127`)**: With `SHELTER_D = 2.20 m` and `SHELTER_H = 2.70 m`, lines 121–123 build the `6.00 m`-long back wall (at `x = 2.10 m`) and both side walls (`x = 0.50..2.20 m`) as flat horizontal rectangles rising to **`y = 2.45 m`** (`SHELTER_H - 0.25`). Meanwhile, lines 124–127 slope the felt roof slab downward from `x = -0.40 m` (`top_y = 2.70 m, bottom_y = 2.57 m`) to `x = +2.45 m` (`top_y = 2.30 m, bottom_y = 2.17 m`). At the back wall (`x = 2.10 m`), the roof's **outer top surface** sits at only **`y = 2.349 m`** (`bottom_y = 2.219 m`), so the entire `6.00 m`-long back wall and the rear `0.68 m` of both side walls pierce straight up through the felt waterproofing, protruding **`+0.101 m` (`10.1 cm`)** above the roof top as a brown U-shaped ridge clearly visible in panel 2 of `study-ferry_shelter_current.jpg` across all `3` ferry landings.
- **Remedy (staged design note only)**: In `art/ferry_landing.py:121-123`, trim the back wall height to `y = 2.22 m` (flush inside the roof soffit at `x = 2.10 m`) and replace the two rectangular side walls with sloped trapezoids running from `y = 2.44 m` at `x = 0.50 m` down to `y = 2.22 m` at `x = 2.20 m` so every wall terminates cleanly under the sloped roof.

## Matching in-game check (Godot)

- Teleport to cell `-22,-26` (`ferry_coldacre`), walk out `Walk1`–`Walk6` toward `Stage` (`-24, 2.1, 40`) and look south across the roof of `Shelter` (`-27.4, 2.1, 47`) from the gangway to verify the brown U-shaped timber wall top poking `10 cm` up through the dark felt roof.

## Missing evidence

- No live Godot in-engine screenshot of `ferry_coldacre` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/ferry_shelter.glb`, `art/ferry_landing.py`, and `mods/base/blocks/ferry_coldacre.tscn`.
