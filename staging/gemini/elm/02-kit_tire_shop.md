# Row 02 · `kit_tire_shop` (OutTireShop · `oxgate_strip_1w`)

- **Cell · scene · child**: `-65,76` · `mods/base/blocks/oxgate_strip_1w.tscn` · `Buildings/OutTireShop`
- **Scene transform**: `Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, 16.8, 0, -7.5)` (local `+Z` faces East toward Elm Street)
- **Source**: `art/kit_tire_shop.py` (git blob `5cf9f6f347f0858ef7f33f4520275f4cc982b9c0`)
- **Reuse count & every use**: **3 live instances** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_1w.tscn` (`1`)
  - `mods/base/blocks/oxgate_strip_6w.tscn` (`1`)
  - `mods/base/blocks/oxgate_strip_9e.tscn` (`1`)
  - `tools/make_oxgate_crossroads.py:28` (`"tire shop": ("kit_tire_shop", 24.0, 18.0, 6.8)`)
- **Metrics (live untouched GLB)**: `3,084` tris (`2,184` seen across `19` surfaces + `900` `solid-colonly`), `180,296` bytes, bbox `24.13 × 18.62 × 6.77 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: `survey-done` (survey & measured drawing only; no code/GLB patch staged).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, street `h = 1.25 m` + close counter/bay `h = 1.65 m` with Borg 220 in Bay 2): [02-kit_tire_shop_current.jpg](02-kit_tire_shop_current.jpg)
- Measured elevation & plan drawing: [02-kit_tire_shop_drawing.svg](02-kit_tire_shop_drawing.svg)

## One Thing to Prove — Survey Verdict

> *On the 24 × 18 shop distinguish two left service bays from the right counter by their jambs. Trace a car in and a person to the counter.*

- **What already works**: The `24.00 × 18.00 m` shell separates industrial service bays on the left (`x = -7.60`, `-0.60`, `4.00 × 3.60 m` clear, crimson steel frames + outboard gold bollards, `0.635 m` Borg mirror clearance/side, `4.80 m` clear between lift columns, `13.80 m` bay depth) from the brick-wainscoted customer reception wing on the right (`x = +3.60..+12.00`, `1.80 × 2.35 m` front door straight to the `5.20 m` counter at `z = -0.20`, plus `1.30 × 2.20 m` shop door and `4.40 m` viewing glass into the bays).
- **Human contact point (`1.75 m` / `1.65 m` eye)**: At the right entrance (`x = +7.80`), the doorway jambs are raw white concrete block with no vertical aluminum storefront framing, pull handles, or entry mat; inside, the 3 waiting chairs (`x = 4.45`) float without leg frames, and the `1.18 m` counter top is bare.
- **Proposed improvement (one concrete finish change, zero new surfaces)**: Wrap the `1.80 × 2.35 m` right customer doorway jambs in full-depth brushed `aluminum` storefront framing with pull/push bars and a dark entry mat so the commercial entrance jambs contrast crisply against the crimson-steel / gold-bollard bay jambs; ground the 3 waiting-room chairs on `steel` leg frames and place a compact POS register on the counter.

## Missing Checks

- Live Godot runtime capture (`oxgate_strip_1w`, noon & rainy `21:00`), GPU ms, and interactive Borg 220 bay drive-in / waiting-chair seat check (not run in this staging worktree; no propagation before Row 01 Godot review & walaby verdict).

## Next Action

Hold any model edit until Row 01 (`kit_showroom`) passes Godot review and walaby's verdict; then apply the single aluminum-jamb & counter/chair finish pass across all 3 live instances.
