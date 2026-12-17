# Row 08 · `kit_drugstore` (Anchor · `oxgate_strip_5w`)

- **Cell · scene · child**: `-65,80` · `mods/base/blocks/oxgate_strip_5w.tscn` · `Buildings/Anchor`
- **Scene transform**: `Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, -27.0, 0, -21.0)` (local `+Z` recessed vestibule faces East toward Elm Street)
- **Source**: `art/kit_drugstore.py` (git blob `1f7944d33463cf46fb4fd75b1bef1c54921f6951`)
- **Reuse count & every use**: **4 live instances** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_1w.tscn` (`1`), `5w` (`1`), `6e` (`1`), `9e` (`1`)
  - `tools/make_oxgate_crossroads.py:32` (`"drugstore": ("kit_drugstore", 30.0, 22.0, 7.4)`)
- **Metrics (live untouched GLB)**: `2,220` tris (`1,476` seen across `23` surfaces + `744` `solid-colonly`), `134,632` bytes, bbox `30.12 × 22.16 × 7.41 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, lot view `h = 1.25 m` + recessed vestibule `h = 1.65 m`): [08-kit_drugstore_current.jpg](08-kit_drugstore_current.jpg)
- Measured plan & central elevation drawing: [08-kit_drugstore_drawing.svg](08-kit_drugstore_drawing.svg)

## One Thing to Prove — Survey Verdict

> *See the central 2.20 × 2.35 entry from the lot. Place a customer at the first shelf end and retain the 3.20 aisles.*

- **What already works**: The `6.80 m` stepped central brick crest, `22.0 × 1.15 m` blank sign band, hunter-green vitrolite bulkheads, and lit `1.60 m` recessed vestibule make the central `2.20 × 2.35 m` double entry unmistakable from the lot. Inside, the `3.20 m` sage center runner sits within a `7.16 m` wide central aisle flanked by five low `1.28 m` stocked gondolas (`2.76 m` clear side aisles between `3.60 m`-spaced gondolas) so a standing `1.75 m` customer (`1.65 m` eye) at the first shelf end (`x = +3.80, z = +5.90`) rises cleanly above the shelves and remains visible from outside.
- **Human contact point (`1.75 m` / `1.65 m` eye)**: Inside the recessed vestibule (`z = +9.40`), the `2.20 × 2.35 m` doorway and flanking sidelights sit in bare brick jambs with no vertical ribbed `aluminum` door framing, pull/push bars, or entry walk-off mat.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Frame the recessed `2.20 × 2.35 m` vestibule doorway and sidelights in ribbed `aluminum` jambs/headers matching the outer showcase windows, add vertical door pulls + interior push bars, and place a flush dark entry mat inside the vestibule threshold (preserving the `1.28 m` shelf height, `3.20 m` runner, and fountain stools).

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_5w`, noon & rainy `21:00`), GPU ms across all 4 instances, and interactive standing-customer check at the first shelf end with `human_rig`.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single vestibule aluminum framing/hardware & mat pass (`4` live instances).
