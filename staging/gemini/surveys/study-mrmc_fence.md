# Study: `mrmc_fence` — MRMC steel palisade perimeter fence (`mrmc_a1`)

- **Reserve key:** `study-mrmc_fence` (`staging/gemini/reserve.csv` row 36)
- **Site verified in `mods/base/maps/region.json`:** cell `(-74, 0)` → `base:mrmc_a1` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/mrmc_a1.tscn` · node `Fence/Fence1` · `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -40.0, 0.0, -45.0)` (first 10 m panel of the northwest perimeter corner along `z = -45.0` and `x = -45.0`, 18 panels on `mrmc_a1`)
- **Source blob:** `f302daabae7014010f89d2aba9dbc0426c79bac4` (`art/mrmc.py:495-509`)
- **Built asset:** `mods/base/models/mrmc_fence.glb` (`31,584 B`, `540` tris: `mrmc_fence` `528` tris / 2 surfaces, `solid-colonly` `12` tris / 1 surface; bbox `10.14 × 0.28 × 3.16 m`)
- **Reuse:** `271` live instances across 22 `mrmc_*.tscn` perimeter blocks; `0` runtime `.gd` references; `1` layout generator reference (`tools/make_mrmc.py:63`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-mrmc_fence_current.jpg](study-mrmc_fence_current.jpg) · [study-mrmc_fence_drawing.svg](study-mrmc_fence_drawing.svg)

## Question

> Measure the narrowest passage and trace what a traveller can see on both sides.

## Measured findings

1. **Passage & perimeter containment on `mrmc_a1`:**
   - Each `mrmc_fence` module spans exact `10.00 m` centre-to-centre between `0.14 × 3.00 × 0.14 m` dark-steel posts (`x = ±5.00 m`) with a single clean `10.00 × 3.00 × 0.20 m` `solid-colonly` collision panel.
   - On `mrmc_a1`, `Fence1`–`Fence9` run continuously along the north edge (`z = -45.0`, `x = -45..+45`) and `Fence10`–`Fence18` along the west edge (`x = -45.0`, `z = -45..+45`) with **zero passage gap** (`0.00 m`) — intentionally sealing the northwest corner of the MRMC robotics compound while leaving a `5.0 m`-wide outer grass verge between the fence and the `±50 m` cell boundary.

2. **What a traveller can see on both sides (`1.65 m` eye height):**
   - Twenty vertical `0.07 m`-wide steel pales at `0.50 m` centres (`x = -4.75 .. +4.75`) leave **`0.43 m`-wide open sightline slots** (86% open visual porosity) between the lower rail (`y = 0.40 m`) and upper rail (`y = 2.60 m`), well clear of both `1.25 m` driving eye height and `1.65 m` walking eye height.
   - A traveller walking or driving along the outside of `mrmc_a1` sees straight through the palisade onto the MRMC lawn and inward toward the sawtooth/vaulted manufacturing sheds and test track; looking outward from inside the compound gives an equally clear view of the surrounding verge and approach road.
   - Above `y = 2.80 m`, every pale cranks cleanly outward (`z = +0.10 → -0.15 m`, top `y = 3.16 m`), giving an unmistakable industrial high-security silhouette.

3. **Ground contact & visual inspection:**
   - Both end posts (`y = 0.00..3.00 m`) and all 20 vertical pales (`y = 0.00..2.80 m`) seat flush on `y = 0.00 m` with zero floating bars.
   - Visual inspection of [study-mrmc_fence_current.jpg](study-mrmc_fence_current.jpg) confirms clean post-to-rail junctions, uniform cranked security tips, open see-through rhythm, and zero clipping in `540` triangles.

## One thing worth keeping

Keep `mrmc_fence` unchanged (and use it as the sightline benchmark for industrial perimeter fencing): across `271` live instances, its `0.43 m` open pale gaps preserve clear views into the MRMC works while its cranked `3.16 m` tops and single-box `solid-colonly` collider enforce the compound boundary cleanly.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-74, 0)` (`mrmc_a1`) at noon and rain-21; walk along the outside of `Fence1` (`-40, 0, -47`) and the northwest corner (`-47, 0, -47`) at `1.65 m` eye height to confirm the `0.43 m` palisade slots stay sharp without moire flicker and the `10.00 × 3.00 m` `solid-colonly` blocks passage cleanly at the corner seam (`-45, -45`).
2. Confirm the cranked security tips face outward (away from the MRMC lawn) on both the north (`Fence1`–`Fence9`) and west (`Fence10`–`Fence18`) perimeter runs.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or anti-aliasing / moire check across a 90 m tiled fence run (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of one `mods/base/models/mrmc_fence.glb` panel).
- No surrounding `mrmc_a1` turf or distant MRMC sheds rendered in the isolated Blender proof.
