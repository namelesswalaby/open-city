# Row 03 · `kit_medical_supply` (Anchor · `oxgate_strip_1e`)

- **Cell · scene · child**: `-64,76` · `mods/base/blocks/oxgate_strip_1e.tscn` · `Buildings/Anchor`
- **Scene transform**: `Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, 30.0, 0, -21.0)` (local `+Z` faces West toward Elm Street)
- **Source**: `art/kit_medical_supply.py` (git blob `cd1e88cb22e9cd549c5436e5116c51b99b10df75`)
- **Reuse count & every use**: **3 live instances** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_1e.tscn` (`1`)
  - `mods/base/blocks/oxgate_strip_5e.tscn` (`1`)
  - `mods/base/blocks/oxgate_strip_8w.tscn` (`1`)
  - `tools/make_oxgate_crossroads.py:28` (`"medical supply": ("kit_medical_supply", 30.0, 16.0, 6.4)`)
- **Metrics (live untouched GLB)**: `2,328` tris (`1,548` seen across `21` surfaces + `780` `solid-colonly`), `138,700` bytes, bbox `30.12 × 16.06 × 6.42 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, street `h = 1.25 m` + close double entry `h = 1.65 m`): [03-kit_medical_supply_current.jpg](03-kit_medical_supply_current.jpg)
- Measured elevation & entry-to-counter section drawing: [03-kit_medical_supply_drawing.svg](03-kit_medical_supply_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Retain the 20 × 1.15 fascia on the 30 × 16 store. Show the double entry between display cases with a standing customer visible through it.*

- **What already works**: The `30.00 × 16.00 m` clinical showroom retains its crisp `20.00 × 1.15 m` blank `sign_panel` fascia framed by blue/teal bands over the flush `1.40 m` front canopy (`5.6 m` clear between the inner columns). The zero-step (`FLOOR_Y = 0.02 m`) `2.60 × 2.45 m` central double doorway sits cleanly between the two `5.20 m` inner display windows and low `1.43 m` display cases, keeping a `1.75 m` standing customer (`1.65 m` eye) and the `7.60 m` rear fitting counter (`z = -1.90`) clearly visible through the opening.
- **Human contact point (`1.75 m` / `1.65 m` eye)**: The `2.60 × 2.45 m` central doorway jambs are bare stucco with no vertical aluminum frame returns, door pulls, or push bars, and the `7.60 m` fitting counter directly facing the entrance is bare.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Add full-depth brushed `aluminum` door jambs + `steel` vertical pull/push bars + a flush dark walk-off mat at the `2.60 × 2.45 m` zero-step entry, and place two compact POS terminals on the `7.60 m` fitting counter directly visible on the entry axis.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_1e`, noon & rainy `21:00`), GPU ms, and in-engine standing-customer visibility check with `human_rig` (`Windows 407`).

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single door-jamb/hardware & counter POS finish pass across all 3 live instances.
