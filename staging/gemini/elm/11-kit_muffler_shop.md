# Row 11 · `kit_muffler_shop` (OutMufflerShop · `oxgate_strip_7e`)

- **Cell · scene · child**: `-64,82` · `mods/base/blocks/oxgate_strip_7e.tscn` · `Buildings/OutMufflerShop`
- **Scene transform**: `Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, -13.8, 0, -7.5)` (local `+Z` bays face West toward Elm Street)
- **Source**: `art/kit_muffler_shop.py` (git blob `e4602e53c5c9ccf80dcba97d49ff74d2c2cfb764`)
- **Reuse count & every use**: **3 live instances** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_2e.tscn` (`1`), `5w` (`1`), `7e` (`1`)
  - `tools/make_oxgate_crossroads.py:34` (`"muffler shop": ("kit_muffler_shop", 22.0, 16.0, 6.3)`)
- **Metrics (live untouched GLB)**: `2,892` tris (`2,016` seen across `20` surfaces + `876` `solid-colonly`), `167,636` bytes, bbox `22.13 × 16.56 × 6.34 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, 3-bay brick street view `h = 1.25 m` + Bay 2 straight-in view `h = 1.65 m` with Borg 220): [11-kit_muffler_shop_current.jpg](11-kit_muffler_shop_current.jpg)
- Measured plan & Bay 2 longitudinal section drawing: [11-kit_muffler_shop_drawing.svg](11-kit_muffler_shop_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Read the rear pipe bender through the opening. Keep the 13.9 service depth and trace a mechanic beside the car.*

- **What already works**: All three `3.80 × 3.40 m` drive-in bays (`x = -2.20, +3.10, +8.40`) feature crisp navy steel frames + ochre bollards (`0.535 m` Borg 220 mirror spare/side, `1.50 m` headroom spare), `4.60 m` outboard 2-post lifts leaving a `1.31 m` clear walking lane for a mechanic beside a parked Borg 220, and a full `13.90 m` clear bay depth (`z = -6.20..+7.70`).
- **Key audit catch**: Although `art/kit_muffler_shop.py`'s docstring mentions *"rear exhaust-pipe racks & pipe bender"*, lines 170–179 build ONLY the two rear exhaust-pipe/muffler racks (`x = -2.00` and `+8.20`) — **there is currently NO hydraulic pipe bender mesh behind Bay 2** (`11-kit_muffler_shop_current.jpg`, right panel confirms the empty rear door behind the Borg!).
- **Human contact point (`1.75 m` / `1.65 m` eye)**: Inside Bay 2 a mechanic has `1.31 m` clear beside the truck (`1.75 m` tall clearing the lift crossbeam at `3.58 m`); in the West waiting room, the `1.50 × 2.25 m` doorway has bare brick jambs and the waiting bench (`x = -10.15`) floats without legs.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Add a compact hydraulic exhaust pipe bender (`navy` cabinet, `ochre` hydraulic die head, bent `steel` exhaust tube) tucked cleanly at `x = +4.65, z = -6.85` (strictly behind `z = -6.20`, preserving the full `13.90 m` service depth and immediately readable through Bay 2), plus `aluminum` door jambs and grounded bench legs in the waiting room.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_7e`, noon & rainy `21:00`), GPU ms across 3 instances, and interactive Borg bay drive-in / mechanic walk-around test.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then add the rear hydraulic pipe bender + waiting-room door jambs/bench legs (`3` live instances).
