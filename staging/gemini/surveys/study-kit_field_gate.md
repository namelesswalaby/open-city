# Study: `kit_field_gate` — 4.9 m galvanised farm field gate (`oxgate_edge_s5`)

- **Reserve key:** `study-kit_field_gate` (`staging/gemini/reserve.csv` row 26)
- **Site verified in `mods/base/maps/region.json`:** cell `(-60, 85)` → `base:oxgate_edge_s5` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_edge_s5.tscn` · node `Buildings/FieldGate` · `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -4.7, 0, -35.0)` (rotated `180°` so local `+Z` gravel apron extends north toward `Ditch`'s `x = -4.70` culvert entrance)
- **Source blob:** `ba318b1762b981067f3d37d648c2d9fd9b45a900` (`art/kit_field_gate.py`)
- **Built asset:** `mods/base/models/kit_field_gate.glb` (`21,568 B`, `288` tris across 4 parts: `kit_field_gate` `96` tris / 5 surfaces, `solid-colonly` `24` tris, `gate` `156` tris / 3 surfaces, `gate-colonly` `12` tris; bbox `5.60 × 3.05 × 1.69 m`)
- **Reuse:** `1` live instance (`oxgate_edge_s5.tscn`); `0` runtime `.gd` references; `1` layout generator reference (`tools/make_oxgate_edge.py:83`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_field_gate_current.jpg](study-kit_field_gate_current.jpg) · [study-kit_field_gate_drawing.svg](study-kit_field_gate_drawing.svg)

## Question

> Measure the narrowest passage and trace what a traveller can see on both sides.

## Measured findings

1. **Narrowest passage:**
   - Two heavy timber gateposts (`0.22 × 1.65 × 0.22 m` at `local x = ±2.56 m`, inner faces at `±2.45 m`) frame an exact **`4.90 m` clear opening**.
   - In its default shut state, the five-bar galvanised steel `gate` leaf (`4.90 m` span, rails `y = 0.24..1.38 m`) blocks vehicle and foot passage via its child `gate-colonly` collider (`4.90 × 1.20 × 0.12 m`). Because `gate` is a separate named part pivoted cleanly at the hinge post `(-2.45, 0.80, 0.0)` with `gate-colonly` parented to it, swinging the gate open clears the entire **`4.90 m`** width (`1.085 m`/side spare past a Borg 220's `2.73 m` mirrors).
   - Note on site pairing (`oxgate_edge_s5.tscn`): the real bottleneck approaching `FieldGate` from the north is not the `4.90 m` gate itself, but the `2.60 m`-wide culvert pad on `Ditch` (`-4.70, 0, -40.0`) just ahead of it — plus the `0.62 m` grass gap and `0.70 m` vertical height drop caused by `Ditch` being placed at `y = 0.00 m` instead of `-0.68 m` (recorded in [study-kit_ditch_culvert.md](study-kit_ditch_culvert.md)).

2. **What a traveller can see on both sides:**
   - Because the top steel tube sits at `y = 1.38 m` (`0.27 m` below a `1.65 m` pedestrian eye and `0.24 m` off the ground at the bottom rail), sightlines across the open five-bar gate are **completely unobstructed in both directions**:
     - **Looking North (`-Z`, toward the road):** over the `5.60 × 2.70 m` gravel entrance apron (`z = -35.10 .. -37.80`), straight across `Ditch` (`z = -40.0`) toward the Oxgate Mall edge (`oxgate_mall_d4`) and the `29.4 m` water tower rising directly north.
     - **Looking South (`+Z`, into the field):** across `21 m` of open grass meadow before the diagonal brush/oak-poplar tree strips begin at `z = -14.0 .. +44.0 m`.

3. **Ground contact & visual inspection:**
   - Both timber gateposts (`y = 0.00..1.69 m`) and the non-colliding gravel entrance apron (`y = 0.00..0.04 m`) rest flush on grade.
   - Visual inspection of [study-kit_field_gate_current.jpg](study-kit_field_gate_current.jpg) confirms clean hinge-eye seating on the west post, crisp diagonal brace joinery, wrapped iron chain and hanging brass padlock at the east latch post, and zero floating parts or z-fighting in just `288` triangles.

## One thing worth keeping

Keep `kit_field_gate` as built: its clean `4.90 m` farm-equipment opening, hinge-pivoted `gate` + `gate-colonly` rig, readable chain-and-padlock latch detail, and grounded gravel apron work cleanly in `288` triangles. (Site alignment with `Ditch` on `oxgate_edge_s5` is tracked under `study-kit_ditch_culvert`.)

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-60, 85)` (`oxgate_edge_s5`) at noon and rain-21; walk onto `FieldGate`'s gravel apron (`-4.7, 0, -36.5`) at `1.65 m` eye height to verify unobstructed sightlines both north (to the water tower) and south (into the brush meadow), and verify `solid-colonly` + `gate-colonly` block passage while the gate is shut.
2. Confirm whether any runtime script swings the `gate` node on `kit_field_gate` (currently `0` `.gd` references); if wired later, verify `gate-colonly` rotates cleanly around `(-2.45, 0.80, 0)` with the visual mesh.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive gate-swing check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_field_gate.glb`).
- No surrounding `oxgate_edge_s5` turf, adjacent `Ditch`, or brush scatter rendered in the isolated Blender proof.
