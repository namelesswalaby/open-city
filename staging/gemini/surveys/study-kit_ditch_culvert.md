# Study: `kit_ditch_culvert` — Roadside ditch & culvert (`oxgate_edge_s5`)

- **Reserve key:** `study-kit_ditch_culvert` (`staging/gemini/reserve.csv` row 24)
- **Site verified in `mods/base/maps/region.json`:** cell `(-60, 85)` → `base:oxgate_edge_s5` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_edge_s5.tscn` · node `Buildings/Ditch` · `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 0.0, 0, -40.0)` (rotated `180°` along the north edge of the cell so local `+X` culvert gravel pad sits at block `x = -4.70, z = -40.0`, aligned directly in front of `FieldGate` at `(-4.7, 0, -35.0)`)
- **Source blob:** `e806650d06a076f0637ea9704e8044fe3e33a828` (`art/kit_ditch_culvert.py`)
- **Built asset:** `mods/base/models/kit_ditch_culvert.glb` (`23,952 B`, `340` tris, `1` seen part `kit_ditch_culvert` / 9 surfaces, `0` collider; bbox `12.00 × 3.16 × 1.14 m`)
- **Reuse:** `1` live instance (`oxgate_edge_s5.tscn`); `0` runtime `.gd` references; `1` layout generator reference (`tools/make_oxgate_edge.py:83`).
- **Status / verdict:** `survey-done`
- **Proof & drawing:** [study-kit_ditch_culvert_current.jpg](study-kit_ditch_culvert_current.jpg) · [study-kit_ditch_culvert_drawing.svg](study-kit_ditch_culvert_drawing.svg)

## Question

> Measure the narrowest passage and trace what a traveller can see on both sides.

## Measured findings

1. **Narrowest passage:**
   - The crossing across the `3.16 m`-wide roadside ditch is the **gravel field-entrance culvert pad** (`local x = +3.40 .. +6.00` → block `x = -6.00 .. -3.40`, `z = -41.58 .. -38.42`), measuring **`2.60 m` wide** along the road axis by `3.16 m` deep across the drain.
   - That `2.60 m` crossing is `2.30 m` narrower than the `4.90 m` `FieldGate` opening directly behind it (`x = -4.70, z = -35.0`). Against a centred Borg 220 (`1.98 m` physics box, `2.22 m` body, `2.73 m` mirrors), the `1.98 m` collision wheels stay inside the pad with `0.31 m`/side, while the `2.73 m` mirrors overhang the vertical earth embankment drop-offs by `6.5 cm`/side (and `kit_ditch_culvert` has `0` collider).
   - Along the ditch itself, the `9.40 m` open V-channel (`local x = -6.00 .. +3.40`) narrows from `3.10 m` at the upper grass shoulders (`z = ±1.55 m`) down to a `0.68 m`-wide dark silty invert (`z = ±0.34 m`) meeting the `Ø 0.59 m` corrugated steel culvert pipe mouth (`local x = +3.02 .. +3.46`).

2. **What a traveller can see on both sides (`oxgate_edge_s5`):**
   - **North (`-Z`, road side):** completely open across the north edge of cell `(-60, 85)` looking toward `oxgate_mall_d4` (`(-60, 84)`) and Oxgate's water tower (`29.4 m` tall, rising directly north across the road!).
   - **South (`+Z`, field side):** immediately `0.62 m` south of the culvert pad (`z = -38.42`) begins `FieldGate`'s `5.60 × 2.70 m` gravel apron (`z = -37.80 .. -35.10`), leading to the locked `4.90 m` five-bar galvanised tube gate (`z = -35.0`). Beyond the gate stretches `21 m` of open grass meadow before the diagonal brush/tree scatter strips begin at `z = -14 .. +44 m` (25 low `2.5–5.0 m` oaks and poplars).

## One demonstrated problem

**`kit_ditch_culvert` is placed at `y = 0.00 m` on uncut flat grass in `oxgate_edge_s5.tscn:18`, violating its own `-0.68 m` sinking rule and perching the entire ditch and gravel crossing `0.68–0.74 m` above grade** (`art/kit_ditch_culvert.py:12-15`, confirmed in both panels of [study-kit_ditch_culvert_current.jpg](study-kit_ditch_culvert_current.jpg)):

- The kit was built with its silty invert at `y = 0.00 m`, upper grass shoulders at `y = +0.68 m`, and gravel driveway top at `y = +0.74 m`, explicitly documenting: *"when placing in a cut roadside swale, sink the instance by `-0.68 m` in Y so the shoulder lips and gravel entrance meet road grade flush."*
- On `oxgate_edge_s5` (`land_ground: true`, uncut flat grade at `y = 0.00 m`), placing `Ditch` at `y = 0.00 m` lifts both green V-trough wings into mid-air with heavy dark undersides, exposes raw `0.68 m`-tall vertical brown earth box walls and an open rectangular culvert notch at the west end (`local x = +6.00`), and creates a **`0.70 m` vertical step** between the non-colliding culvert gravel top (`y = +0.74 m`) and `FieldGate`'s gravel apron (`y = +0.04 m`, `0.62 m` south).
- Because Godot flat ground without a terrain cut would occlude a sunk V-ditch at `y = -0.68 m`, fixing this either requires a real ground swale cut under `Ditch` at `y = -0.68 m`, OR redesigning the on-grade version with low flush shoulder curbs/battered turf embankments and a grade-level culvert crossing that meets `FieldGate` smoothly.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-60, 85)` (`oxgate_edge_s5`) at noon; stand on the north edge at `(-4.7, 0, -44.0)` at `1.65 m` eye height looking south across `Ditch` toward `FieldGate` (`-4.7, 0, -35.0`) to confirm the `+0.74 m` perched earth block, floating V-wing undersides, and `0.70 m` height drop to the gate apron.
2. Drive a Borg 220 across `Ditch` at `x = -4.70` to confirm wheels clip straight through the `0.74 m`-tall uncollided gravel embankment down at `y = 0.00 m`.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive drive-over check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_ditch_culvert.glb` at `y = 0.00 m`, matching `oxgate_edge_s5.tscn:18`).
- No surrounding `oxgate_edge_s5` grass ground, adjacent `FieldGate`, or brush tree scatter rendered in the isolated Blender proof.
