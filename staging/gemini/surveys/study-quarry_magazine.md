# Reserve visual planning study: `quarry_magazine`

## Verified placement & source
- **Reserve row:** `#148` · `study-quarry_magazine`
- **Anchor:** cell `75,53` (`mods/base/maps/region.json` → `base:quarry_bench`, `turn 0`), node `Magazine` in [quarry_bench.tscn](../../../mods/base/blocks/quarry_bench.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 30.0, 0, 12.0)` (east side of the top bench; open iron door faces south `+Z`)
- **Source script:** [art/quarry_pit.py](../../../art/quarry_pit.py#L176-L196) (blob `534f2f88`)
- **Reuse:** `1` live instance (`quarry_bench.tscn`); referenced by `tools/make_quarry_pit.py:297`.
- **Measured mesh (`mods/base/models/quarry_magazine.glb`):** `252` triangles (`156` seen, `96` `solid-colonly`), `18,116` bytes, bounds `3.40 × 3.00 × 3.40 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Workers approach the `+Z` stone wall (`3.00 × 3.00 m` bunker with `0.40 m` thick masonry walls and heavy overhanging concrete roof slab `y = 2.70..3.00 m`) marked by a red hazard diamond (`(-0.6, 2.0, +1.54)`) and enter straight through the open `1.00 m`-wide × `2.00 m`-high doorway (the heavy iron door is swung flat open eastward against the wall on two iron hinges).
- **Tightest clearance at human height (`1.75 m`):** `1.00 m` wide × `2.00 m` high at the open front doorway (`+0.30 m` width margin and `+0.20 m` head margin over the `0.70 × 1.80 m` player), opening into a bare `2.20 × 2.20 m` interior chamber (`2.64 m` ceiling height above the `0.06 m` floor slab).

## Worth keeping (`keep`)
Compact, expressive, zero-defect walkable bunker: thick `0.40 m` stone walls, heavy concrete blast roof, propped-open iron door on aligned hinges, stone lintel, and wordless red hazard diamond all seat cleanly on `y = 0.00 m` ([study-quarry_magazine_current.jpg](study-quarry_magazine_current.jpg)).

## Godot in-game check
Walk inside `Magazine` on the east bench of cell `75,53` (`quarry_bench`) at `1.65 m` eye height: verify smooth passage through the `1.00 × 2.00 m` opening without colliding with the folded-back iron door leaf.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-quarry_magazine_current.jpg](study-quarry_magazine_current.jpg)), measured bunker plan & section ([study-quarry_magazine_drawing.svg](study-quarry_magazine_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime walkthrough check of the `1.00 m` doorway collider margin in cell `75,53`.
