# Study: `quarry_fence` — Chain-link quarry rim fence (`quarry_bench`)

- **Reserve key:** `study-quarry_fence` (`staging/gemini/reserve.csv` row 39)
- **Site verified in `mods/base/maps/region.json`:** cell `(75, 53)` → `base:quarry_bench` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/quarry_bench.tscn` · node `Fence/FenceNorth1` · `Transform3D(0.94749, 0, 0.31978, 0, 1, 0, -0.31978, 0, 0.94749, -23.853, 0, -5.241)` (western start of the north rim chain-link fence flanking the open metro cut; 13 panels on `quarry_bench`)
- **Source blob:** `278e18d9648746407ae54b212e01690eac36ad06` (`art/quarry_works.py:116-127`)
- **Built asset:** `mods/base/models/quarry_fence.glb` (`37,712 B`, `624` tris: `quarry_fence` `612` tris / 4 surfaces, `solid-colonly` `12` tris / 1 surface; bbox `5.30 × 0.30 × 2.46 m`)
- **Reuse:** `124` live instances across all `6` Stanehollow quarry blocks (`quarry_yard` 39×, `quarry_crusher` 20×, `quarry_gate` 18×, `quarry_leap` 18×, `quarry_crane` 16×, `quarry_bench` 13×); `0` runtime `.gd` references; `7` tool references (`tools/make_quarry_pit.py`, `tools/make_quarry_works.py`, `tools/quarry_pit.gd:157`).
- **Status / verdict:** `survey-done`
- **Proof & drawing:** [study-quarry_fence_current.jpg](study-quarry_fence_current.jpg) · [study-quarry_fence_drawing.svg](study-quarry_fence_drawing.svg)

## Question

> Measure the narrowest passage and trace what a traveller can see on both sides.

## Measured findings

1. **Passage & rim layout on `quarry_bench`:**
   - Each `quarry_fence` bay spans `5.00 m` between `0.08 × 2.40 × 0.08 m` vertical steel posts seated in `0.30 × 0.10 × 0.30 m` concrete footing blocks (`x = ±2.50 m`), backed by a `5.00 × 2.40 × 0.10 m` `solid-colonly` barrier.
   - Along the north rim of `quarry_bench`, `FenceNorth1`–`FenceNorth4` (`x = -23.85 .. -9.64`) and `FenceNorth13`–`FenceNorth15` (`x = +33.00 .. +42.47`) flank an intentional **`~40.0 m` open gap** (`FenceNorth5`–`12` omitted) where the Drift headwall opens over Stanehollow's quarry metro station cut (`quarry_bench.tscn:38`). Between tiled panels, post spacing matches exact `5.00 m` centre-to-centre (`0.00 m` gap).

2. **What a traveller can see on both sides (`1.65 m` eye height):**
   - `mesh_panel` (`art/quarry_works.py:88-111`) weaves real diagonal `0.02 m` cross-wires at `0.32 m` pitch between `y = 0.05 m` and `2.20 m`, giving **clear two-way sightlines** straight through the diamond chain link at both walking (`1.65 m`) and driving (`1.25 m`) heights.
   - Looking south into `quarry_bench`, a traveller sees `ConveyorFoot`, the three `CutStack` stone piles, the wrecked `DrillRig`, and the brick `Magazine`; looking north across the rim opens directly onto the Drift headwall and metro cut.

3. **Ground contact:**
   - Both `0.30 × 0.10 × 0.30 m` concrete post footings sit flush at `y = 0.00 m`.

## One demonstrated problem

**The top security wire strand floats unsupported in mid-air `12 cm` behind and `5 cm` above both vertical steel posts on all 124 live quarry fence panels** (`art/quarry_works.py:120-124`, captured directly in panel 2 of [study-quarry_fence_current.jpg](study-quarry_fence_current.jpg)):

- Lines 120–121 build two vertical steel posts at `x = ±2.50, z = 0.00` rising from `y = 0.00` to `y = 2.40 m`.
- Line 124 then adds `f.beam((-2.5, 2.45, -0.12), (2.5, 2.45, -0.12), 0.02, 0.02, m["steel"])` — offset `-0.12 m` in Z and `+0.05 m` above the post tops — with **zero angled crank-arm brackets** connecting the floating wire to either post.
- Adding two short `0.15 m` cranked steel extension arms (`b.beam((x, 2.38, 0.0), (x, 2.45, -0.12), 0.05, 0.05, m["steel"])` at `x = ±2.50`, `+24` tris, `0` new materials) will anchor the wire cleanly across all 124 instances.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(75, 53)` (`quarry_bench`) at noon; walk up to `FenceNorth1` (`-23.85, 0, -5.24`) and look up along the top of the end posts at `1.85 m` eye height to confirm the detached floating top wire strand.
2. Walk along the north fence to the eastern edge of `FenceNorth4` (`-7.3, 0, -10.8`) to verify the `40.0 m` open gap aligns cleanly with Stanehollow Quarry Station's cut and `solid-colonly` holds along `FenceNorth1`–`4` and `FenceWest2`–`6`.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or moire/aliasing check on the `0.02 m` diagonal wires at distance (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of one `mods/base/models/quarry_fence.glb` bay).
- No surrounding `quarry_bench` gravel ground, `ConveyorFoot`, or Drift headwall rendered in the isolated Blender proof.
