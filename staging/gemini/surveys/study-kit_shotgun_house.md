# Visual Planning Study · `study-kit_shotgun_house`

## Verified site & source
- **Reserve row**: `study-kit_shotgun_house` (`staging/gemini/reserve.csv`)
- **Question**: *Trace the address from the street to the threshold and identify the first sign of habitation*
- **Verified cell & block**: `(-80, 93)` -> `base:oxgate_flats_ash_0` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/HouseN3` in `mods/base/blocks/oxgate_flats_ash_0.tscn` — `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -14.62, 0, -25.85)` (rotated `180°` so model `+Z` porch faces North toward Ash Street on a `9.75 m` flats lot, met by `Paving/WalkN3` `1.20 × 5.00 m` centered on the front steps)
- **Source & GLB**: `art/kit_shotgun_house.py` (git blob `24ef8412b7b221af2c367aabf64db7a4f4e0d936`) -> `mods/base/models/kit_shotgun_house.glb` (`231,828` bytes, `4,128` tris = `3,312` seen across `12` surfaces + `816` `solid-colonly`, bbox `5.16 × 17.34 × 6.745 m`)
- **Reuse & script references**: **`214` live instances** across all 21 Oxgate Flats blocks (`oxgate_flats_*`). Zero `.gd` script overrides (`tools/make_oxgate_flats.py` places and game-paints `siding`/`siding_line`/`roof`/`trim`/`door`).
- **Proof & drawing**: [study-kit_shotgun_house_current.jpg](study-kit_shotgun_house_current.jpg) (Blender 5.3.0 EEVEE: street approach `h=1.25 m` + `1.65 m` eye view from front steps straight down the aligned `x = +0.95` doorway axis), [study-kit_shotgun_house_drawing.svg](study-kit_shotgun_house_drawing.svg)

## Answer to the row's question
Walking south off Ash Street along the `1.20 m` concrete walk (`WalkN3`), the visitor climbs **3 timber steps** (`3 × 18.3 cm` rise, `0.30 m` treads, `1.62 m` wide centered at `x = +1.14`, `0.55 m` total rise to `FLOOR_Y = 0.55 m`) through a `1.70 m` clear opening between porch posts (`x = +0.22` and `+2.06`) onto the `1.85 m` deep covered front porch (`z = +8.15..+6.30`). The open **`1.04 × 2.15 m`** front doorway (`0.98 m` clear with the game-painted `door` leaf swung flat against the east jamb) aligns straight down **`x = +0.95 m`** through two `1.06 × 2.15 m` cased interior room partitions and out the open `1.02 × 2.12 m` rear kitchen door (`12.60 m` straight sightline). Because the porch carries no fixture, **the first sign of habitation** along the street approach is only the architectural contrast of the painted open `door` leaf (visible inside the threshold) and the slender red-brick stove chimney on the roof ridge — the porch itself is completely bare.

## Demonstrated problem (staged for later — do not edit live yet)
Across **`214` live residential instances** in the Flats, every front porch lacks three basic address and night-time legibility cues:
1. **No porch light fixture** beside or above the `x = +0.95` doorway (`lamp_warm` is absent from `COLOURS`), leaving all 214 porches unlit at dusk/rain-21.
2. **No mailbox / blank address-number block** on the porch post or door jamb, and **no cheek handrails** flanking the 3 front steps (`0.55 m` drop). Adding a compact porch sconce + wall mailbox + slim step rails would enrich 214 street addresses in one edit while keeping the `1.70 m` step entry unobstructed.

## Matching in-game Godot check
- At `(-80, 93)` (`oxgate_flats_ash_0`), stand on Ash Street facing `HouseN3` (`-14.62, -25.85`) at noon and rain-21, verify `WalkN3` alignment with the 3 front steps (`x = +1.14` local), and walk straight through the `x = +0.95` shotgun axis out the back kitchen steps into `YardN3` (`kit_backyard_a`).

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21 with game-painted siding palettes), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
