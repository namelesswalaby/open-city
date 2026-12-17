# Row 05 · `kit_roadside_pharmacy` (Anchor · `oxgate_strip_2e`)

- **Cell · scene · child**: `-64,77` · `mods/base/blocks/oxgate_strip_2e.tscn` · `Buildings/Anchor`
- **Scene transform**: `Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, 26.0, 0, -21.0)` (local `+Z` faces West toward Elm Street)
- **Source**: `art/kit_roadside_pharmacy.py` (git blob `260fb7618f66baaa31678f6b030e63154e676679`)
- **Reuse count & every use**: **1 live instance** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_2e.tscn` (`1`)
  - `tools/make_oxgate_crossroads.py:29` (`"pharmacy": ("kit_roadside_pharmacy", 30.0, 24.0, 7.9)`)
- **Metrics (live untouched GLB)**: `2,196` tris (`1,440` seen across `23` surfaces + `756` `solid-colonly`), `132,372` bytes, bbox `30.74 × 24.645 × 7.90 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, street corner `h = 1.25 m` + close South entry `h = 1.65 m`): [05-kit_roadside_pharmacy_current.jpg](05-kit_roadside_pharmacy_current.jpg)
- Measured plan & SW corner elevation drawing: [05-kit_roadside_pharmacy_drawing.svg](05-kit_roadside_pharmacy_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Make the two entries legible under the brow. Trace the 2.40 × 2.45 opening through to all five aisles.*

- **What already works**: The raised `7.45 m` SW corner tower, blank sign bands (`14.0 × 1.15`, `7.8 × 1.15`, `5.6 × 1.15 m`), dual `0.65 m` burgundy eyebrows, and open interior plan work cleanly: the `2.40 × 2.45 m` South opening (`x = -10.50`) and `2.00 × 2.45 m` West opening (`z = +8.50`) feed a `>3.6 m` cross-aisle past front checkout (`z = +4.20`) straight into all **5 parallel retail aisles** (`2.94 m` clear between gondolas) and the elevated white rear Rx counter (`z = -8.20`).
- **Human contact point (`1.75 m` / `1.65 m` eye)**: Both open doorway jambs are bare brick without vertical `bronze` storefront frames or pull/push hardware, and neither burgundy eyebrow carries underside soffit lighting — making the two open doors blend visually into the flanking dark corner glazing at distance and in night rain.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Frame BOTH corner entrances (`2.40 × 2.45 m` +Z and `2.00 × 2.45 m` -X) in full-depth `bronze` jambs/headers with brushed `aluminum` pull/push bars, flush entry mats, and recessed `lamp_rx` downlight discs centered directly under the burgundy brows above each doorway.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_2e`, noon & rainy `21:00`), GPU ms, and interactive walk-through of both corner doors and all 5 aisles.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single bronze corner-entry jamb/brow-light pass (`1` live instance).
