# Row 14 · `kit_used_car_office` (UsedCars · `oxgate_strip_9w`)

- **Cell · scene · child**: `-65,84` · `mods/base/blocks/oxgate_strip_9w.tscn` · `Buildings/UsedCars`
- **Scene transform**: `Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, -5.0, 0, 0.0)` (local `+Z` covered stoop faces East toward Elm Street; stoop edge sits at block `x = 0.0`)
- **Source**: `art/kit_used_car_office.py` (git blob `47fc03efe1508ccfc8dcb9b7728fae450ff9fa2e`)
- **Reuse count & every use**: **2 live instances** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_9w.tscn` (`1`)
  - `mods/base/blocks/oxgate_edge_s1.tscn` (`1`)
  - `tools/make_oxgate_crossroads.py:36`, `tools/make_oxgate_edge.py:78`
- **Metrics (live untouched GLB)**: `1,356` tris (`840` seen across `15` surfaces + `516` `solid-colonly`), `83,492` bytes, bbox `14.48 × 10.51 × 5.00 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured stoop/entry drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, covered stoop & wrap glass `h = 1.25 m` + `0.10 m` step & `1.40 × 2.25 m` entry close-up `h = 1.65 m`): [14-kit_used_car_office_current.jpg](14-kit_used_car_office_current.jpg)
- Measured elevation behind `9w` parked cars & enlarged step/latch human-contact section: [14-kit_used_car_office_drawing.svg](14-kit_used_car_office_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Pick out the stoop from between parked cars. Show the step and latch against the hand at the 1.40 × 2.25 entry.*

- **What already works**: The `14.00 × 10.00 m` sales office (`14 × 8 m` shell + `2.00 m` covered front stoop) rises cleanly above parked used-car stock (`1.45–1.90 m` tall) with its `11.20 × 0.82 m` blank `sign_panel` at `y = 3.87 m`, bright yellow eave fascia stripe (`y = 3.35 m`), four navy posts, and `3.40 m` soffit light strip.
- **Lot survey note (`oxgate_strip_9w.tscn`, left untouched)**: `Car2` (black sedan at block `(3.2, 0.3, 0.0)`) currently parks `3.2 m` directly on the center axis of the stoop (`z = 0.0`), flanked by `Car1` (`z = -2.7`) and `Car5` (`z = +2.7`). Leaving `Bay4`–`Bay5` open on `9w` would give a direct walkway gap between parked cars without changing the building.
- **Human contact point (`1.75 m` / `1.65 m` eye / `1.05 m` hand height)**: The `0.10 m` concrete stoop step (`FLOOR_Y = 0.10 m`) blends into grey asphalt with no step-edge nosing strip; the `1.40 × 2.25 m` entry has bare cream siding jambs; the swung-in aluminum door leaf lacks a lever latch/handle at hand height (`y = 1.05 m`); and the 3 interior waiting chairs float without legs or backs.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Add a contrasting `yellow` safety edge-nosing strip along the `0.10 m` concrete stoop lip, wrap the `1.40 × 2.25 m` entry in full-depth `aluminum` jambs with a `steel` lever latch & push plate at `y = 1.05 m` hand height, and ground the 3 waiting chairs with steel legs and backrests.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_9w`, noon & rainy `21:00` with parked lot stock in frame), GPU ms across 2 instances, and interactive stoop step / door / waiting-chair test with `human_rig`.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single stoop-nosing, door-jamb/latch & grounded-chair pass (`2` live instances).
