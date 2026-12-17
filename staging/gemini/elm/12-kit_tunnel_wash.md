# Row 12 · `kit_tunnel_wash` (OutCarWash · `oxgate_strip_8w`)

- **Cell · scene · child**: `-65,83` · `mods/base/blocks/oxgate_strip_8w.tscn` · `Buildings/OutCarWash`
- **Scene transform**: `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 6.8, 0, -9.0)` (placed **sideways**: `26 m` tunnel runs North–South parallel to Elm Street, `+Z` wet entry faces South, 5 East observation windows face Elm Street)
- **Source**: `art/kit_tunnel_wash.py` (git blob `513acdb4d1939ebdda24f2ed17f13526d9c7c7be`)
- **Reuse count & every use**: **1 live instance** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_8w.tscn` (`1`)
  - `tools/make_oxgate_crossroads.py:35` (`"car wash": ("kit_tunnel_wash", 10.0, 26.0, 6.4)`)
- **Metrics (live untouched GLB)**: `2,652` tris (`2,004` seen across `18` surfaces + `648` `solid-colonly`), `153,348` bytes, bbox `10.13 × 26.37 × 6.42 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured bore drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, `+Z` wet entrance + straight down `4.20 × 3.40 m` bore at `x = +1.55` with Borg 220): [12-kit_tunnel_wash_current.jpg](12-kit_tunnel_wash_current.jpg)
- Measured both-ends elevation & tunnel plan drawing: [12-kit_tunnel_wash_drawing.svg](12-kit_tunnel_wash_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Mark the wet entrance by its reveal. Draw both ends of the 4.20 × 3.40 bore centred on local x=1.55 and show mirror clearance.*

- **What already works**: Both tunnel ends (`+Z` entry and `-Z` exit) hold an identical `4.20 × 3.40 m` clear bore centred on `local x = +1.55` (`x = -0.55..+3.65`), giving the `2.73 m`-wide Borg 220 **`0.735 m` (735 mm) mirror clearance each side** (`1.11 m` collision clearance, `1.50 m` headroom spare). Non-solid floor conveyor guide rails (`2.36 m` clear), outboard rotary brushes (`3.36 m` clear), high suspended mitter curtains (`+0.65 m` above Borg roof), and exit blowers (`+0.75 m` above Borg roof) all clear cleanly, and the 5 East observation windows showcase the tunnel from Elm Street.
- **Human & driver contact point (`1.25 m` driver / `1.65 m` attendant eye)**: Currently, both `+Z` entrance and `-Z` exit share identical shallow `0.14 m` blue/yellow trim bars (not wrapping the `0.28 m` wall thickness) so drivers approaching sideways along Elm Street cannot distinguish the wet entry end from the dry exit end by its reveal alone; the West `1.15 × 2.20 m` attendant office door also sits in bare block jambs.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Mark the `+Z` wet entrance unmistakably with a full-depth (`0.42 m`) overhanging `blue`/`yellow` splash-hood reveal wrapping the wall depth + a dark wet-apron transverse trench grate across `+Z` (`z = +12.75`, flush at `FLOOR_Y`), leaving `-Z` cleanly dry and thinner by contrast; wrap the West office doorway in `aluminum` jambs.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_8w`, noon & rainy `21:00`), GPU ms, and interactive Borg 220 straight-through tunnel drive check.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single wet-entrance reveal hood/grate & office door-jamb pass (`1` live instance).
