# Study: `kit_park_shelter` — Open-sided park picnic shelter (`oxgate_flats_flint_0`)

- **Reserve key:** `study-kit_park_shelter` (`staging/gemini/reserve.csv` row 30)
- **Site verified in `mods/base/maps/region.json`:** cell `(-80, 91)` → `base:oxgate_flats_flint_0` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_flats_flint_0.tscn` · node `Buildings/Shelter` · `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 25.0, 0, -26.0)` (NE park corner overlooking the baseball diamond; `ShelterPath` docks dead-centre from the north)
- **Source blob:** `1778e8f754af902b1a62f5ad1424f14b57b3eae6` (`art/kit_park_shelter.py`)
- **Built asset:** `mods/base/models/kit_park_shelter.glb` (`129,436 B`, `2,252` tris: `kit_park_shelter` `1,844` tris / 10 surfaces, `solid-colonly` `408` tris / 1 surface; bbox `12.68 × 8.89 × 5.53 m`)
- **Reuse:** `1` live instance (`oxgate_flats_flint_0.tscn`); `0` runtime `.gd` references; `2` layout references (`tools/make_oxgate_flats.py:40,282`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_park_shelter_current.jpg](study-kit_park_shelter_current.jpg) · [study-kit_park_shelter_drawing.svg](study-kit_park_shelter_drawing.svg)

## Question

> Locate the public approach or operating point and measure its tightest clearance at human height.

## Measured findings

1. **Public approach on `oxgate_flats_flint_0`:**
   - The open-sided `12.00 × 8.00 m` pavilion sits in the northeast corner of the Flats ballfield park at `(25.0, 0, -26.0)` inside dedicated tree-clear zones (`[17, -32, 33, -20]` and `[23, -39, 27, -26]`).
   - Concrete `ShelterPath` (`2.00 × 9.00 m` at `(25.0, 0, -34.5)`, spanning `z = -39.0 .. -30.0`) runs straight from the Flint Street sidewalk to the exact centre of the shelter's north concrete slab edge (`z = -30.0`, `0` gap). Because all four sides are completely open between the eight limestone-pier cedar posts, visitors can also step onto the `+0.10 m` concrete pad from the ballfield lawn on the south, west, or east.

2. **Tightest clearance at human height (`1.65 m` eye / `1.75 m` tall):**
   - **Perimeter bay openings:** eight limestone pier plinths (`0.62 m` caps at `x = ±5.40, ±1.80 m`, `z = ±3.40 m`) create three wide `2.98 m`-clear bays along both long sides and `6.18 m`-clear open gable ends.
   - **Interior walkways around the 2×2 picnic tables (`2.40 × 1.56 m` each at `x = ±2.75, z = ±1.55`):**
     - Central north–south walkway (`x = -1.55 .. +1.55`): **`3.10 m` clear**.
     - Central east–west walkway (`z = -0.77 .. +0.77`): **`1.54 m` clear** between opposing bench edges.
     - Perimeter bench-to-pier gap (`z = ±2.33` bench outer edge to `z = ±3.09` pier cap edge, or around the SE metal trash barrel at `(5.25, 2.35)`): **`0.76 m`** straight opposite a pier (`1.28 m` diagonal around pier corners, `1.00 m` clear between the SE table end and trash barrel).
   - **Overhead clearance:** lowest timber knee-brace anchor sits at `y = 2.28 m` (`2.18 m` clear above the `+0.10 m` slab); roof eave soffit at `2.74 m` (`2.64 m` clear) and tie beams at `2.92 m` (`2.82 m` clear).

3. **Ground contact & visual inspection:**
   - The `12.00 × 8.00 m` concrete floor slab extends `-0.35 m` below grade (`y = -0.35 .. +0.10 m`); all eight limestone piers, four A-frame picnic tables, and the SE iron trash barrel seat solidly on the slab.
   - Visual inspection of [study-kit_park_shelter_current.jpg](study-kit_park_shelter_current.jpg) confirms crisp king-post timber trusses, clean diagonal knee braces, grounded A-frame legs, standing-seam green metal roof ribs, and zero floating geometry or clipping.

## One thing worth keeping

Keep `kit_park_shelter` unchanged: its buried `-0.35 m` slab, exposed king-post trusses on stone-capped cedar piers, open `3.10 m` / `1.54 m` cross-aisles between four grounded picnic tables, and clean `2,252`-triangle mesh read immediately as a classic Midwest park shelter.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-80, 91)` (`oxgate_flats_flint_0`) at noon and rain-21; walk south down `ShelterPath` (`25, 0, -34.5`) onto the `+0.10 m` concrete pad, walk both the `3.10 m` central aisle and `1.54 m` cross-aisle between the four picnic tables, and confirm smooth collider stepping and no tree-scatter encroachment inside the clear boxes.
2. Verify sightlines from the picnic tables southwest across the baseball diamond (`Infield` at `(-19, 0, 19)`) are clear.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive walk-through check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_park_shelter.glb`).
- No surrounding `oxgate_flats_flint_0` `ShelterPath`, baseball infield, benches, or park tree scatter rendered in the isolated Blender proof.
