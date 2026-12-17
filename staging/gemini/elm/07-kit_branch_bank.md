# Row 07 · `kit_branch_bank` (OutBank · `oxgate_strip_4e`)

- **Cell · scene · child**: `-64,79` · `mods/base/blocks/oxgate_strip_4e.tscn` · `Buildings/OutBank`
- **Scene transform**: `Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, -14.8, 0, -7.5)` (local `+Z` portico faces West toward Elm Street)
- **Source**: `art/kit_branch_bank.py` (git blob `edf1d6d2b635c71cdba82a93a3ef66e97a507116`)
- **Reuse count & every use**: **6 live instances** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_1e.tscn` (`1`), `4e` (`1`), `5w` (`1`), `6e` (`1`), `8e` (`1`), `oxgate_mainnorth_b1.tscn` (`1`)
  - `tools/make_oxgate_crossroads.py:31`, `tools/make_oxgate_hospital.py:80`
- **Metrics (live untouched GLB)**: `1,728` tris (`1,104` seen across `20` surfaces + `624` `solid-colonly`), `101,880` bytes, bbox `20.84 × 18.24 × 6.71 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, street portico & West brow `h = 1.25 m` + close bronze door & ATM `h = 1.65 m`): [07-kit_branch_bank_current.jpg](07-kit_branch_bank_current.jpg)
- Measured elevation & bronze-return detail section: [07-kit_branch_bank_drawing.svg](07-kit_branch_bank_drawing.svg)

## One Thing to Prove — Survey Verdict

> *Draw one bronze frame return against limestone under the 3.05 brow. Retain a 2.20 × 2.45 opening and a clear ATM approach.*

- **What already works**: The `20.00 × 18.00 m` Indiana-limestone and warm-brick branch retains its `2.20 × 2.45 m` central double doorway, `1.60 m` recessed portico (`1.00 m` clear walk to the front-West walk-up ATM at `x = -9.10`, screen centered at `1.55 m`), `3.08 m` West drive-up limestone brow (`2.98 m` clear underside, `1.08 m` spare above Borg 220; docstring notes `3.05 m`), and dignified travertine lobby with check stand, 4-station mahogany/marble teller line, and rear vault door.
- **Human contact point (`1.75 m` / `1.65 m` eye)**: The `2.20 × 2.45 m` doorway jambs and the West drive-up teller window beneath the limestone brow are bare brick without full-depth `bronze` frame returns or door handles, and the walk-up ATM box lacks a protruding keypad/card-slot ledge at hand height (`y = 1.12 m`).
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Wrap the `2.20 × 2.45 m` entry and West drive-up opening in full-depth (`0.34 m`) `bronze` jamb/header returns cleanly meeting the masonry/limestone, add `brass` vertical pull bars on the swung-in bronze leaves, and add a slim `vault_steel` keypad ledge on the walk-up ATM.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_4e`, noon & rainy `21:00`), GPU ms across all 6 repeated instances, and interactive ATM approach / portico walk check.

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single bronze jamb-return, brass pull, and ATM ledge pass (`6` live instances).
