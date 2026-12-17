# Visual Planning Study · `study-kit_furniture_store`

## Verified site & source
- **Reserve row**: `study-kit_furniture_store` (`staging/gemini/reserve.csv`)
- **Question**: *Find the recessed entrance between both display windows*
- **Verified cell & block**: `(-64, 78)` -> `base:oxgate_strip_3e` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Anchor` in `mods/base/blocks/oxgate_strip_3e.tscn` — `Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, 28.0, 0, -21.0)` (model `+Z` faces West across the `78 × 78 m` asphalt lot toward Elm Street; front wall at `x = +18.0`, `51 m` east of the Elm Street verge, clear of Gully's `OutFastFood`)
- **Source & GLB**: `art/kit_furniture_store.py` (git blob `fd58ea1e5a08f3aebd2d5be82bcbb80eeb325718`) -> `mods/base/models/kit_furniture_store.glb` (`139,916` bytes, `2,340` tris = `1,416` seen across `21` surfaces + `924` `solid-colonly`, bbox `30.14 × 20.22 × 7.16 m`)
- **Reuse & script references**: **`3` live instances** across `mods/base/blocks/oxgate_strip_3e.tscn`, `oxgate_strip_6w.tscn`, and `oxgate_mainsouth_d1.tscn`. Zero `.gd` script overrides (`tools/make_oxgate_crossroads.py` and `tools/make_oxgate_hospital.py` place it).
- **Proof & drawing**: [study-kit_furniture_store_current.jpg](study-kit_furniture_store_current.jpg) (Blender 5.3.0 EEVEE: `40 m` driver approach `h=1.25 m` + `1.65 m` eye close-up of recess), [study-kit_furniture_store_drawing.svg](study-kit_furniture_store_drawing.svg)

## Answer to the row's question
Between the two `10.00 × 3.30 m` bronze-mullioned display windows (`x = -14.20..-4.20` and `+4.20..+14.20`, limestone sills at `y = 0.22..0.32 m`), the central `6.40 m` bay steps back **`1.20 m`** (`z = +10.00` to `VEST_Z = +8.80`) beneath a `0.15 m` cedar soffit (`y = 3.90 m`) and a `3.40 m` warm overhead lamp (`y = 3.88 m`). Open double doors (`2.40 × 2.55 m`, `2.30 m` clear leaf-to-leaf with leaves swung cleanly inboard) align directly on the `4.80 m` wide oak promenade (`z = -5.20..+8.80`) straight to the rear walnut sales desk, with `4.40 m` wide lateral turn-ins ahead of the `z = +1.30` backdrop dividers into the Front-West living and Front-East dining vignettes.

## Demonstrated problem (staged for later — do not edit live yet)
Inside the pale cream-limestone `1.20 m` recess, the open `2.40 × 2.55 m` doorway and flanking `1.40 × 3.15 m` sidelights sit in **bare limestone jambs** with no dark-bronze outer perimeter framing matching the adjacent `10.00 m` display windows, no door pull/push bars on the open leaves, and no dark walk-off mat or beveled threshold at the `6 cm` (`FLOOR_Y = 0.06 m`) concrete recess step (`z = +10.00`). From `40 m` on the road approach, the bright pale recess washes out against the limestone jambs instead of reading as a crisp dark-framed entry portal between the two display windows. Fixing this later affects all `3` live instances uniformly and needs zero new material roles (`bronze`, `slate`/`concrete`, `brass`).

## Matching in-game Godot check
- At `(-64, 78)` (`oxgate_strip_3e`), stand on the shared lot `40 m` west of `Anchor` at driver height (`1.25 m`) at noon and rain-21: verify whether the recessed entrance reads clearly between both display windows with Elm Street signage/pylon and lot lighting active.
- Walk in on foot (`1.65 m` eye) across the `6 cm` slab lip at `z = +10.00`, through the `2.30 m` clear doorway, and turn left/right into both front room vignettes to verify zero collider snag on the open door leaves or `z = +1.30` dividers.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21), frame GPU ms, or interactive player collision walk-through (this staging worktree has no `.godot/` import cache and live repo files remain untouched).
