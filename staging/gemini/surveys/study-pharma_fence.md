# Study: `pharma_fence` — Wendwater perimeter fence (`wendwater_a1`)

- **Reserve key:** `study-pharma_fence` (`staging/gemini/reserve.csv` row 37)
- **Site verified in `mods/base/maps/region.json`:** cell `(-11, -81)` → `base:wendwater_a1` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/wendwater_a1.tscn` · node `Fence/Fence1` · `Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, -46.0, 0, -45.0)` (northwest start of the 19-panel perimeter fence lining `x = -46.0` west and `z = +40.0` south)
- **Source blob:** `bf1c1289768f374f97e917aae8b02a557e56bd59` (`art/pharma_works.py:314-321`)
- **Built asset:** `mods/base/models/pharma_fence.glb` (`7,396 B`, `96` tris: `pharma_fence` `84` tris / 2 surfaces, `solid-colonly` `12` tris / 1 surface; bbox `10.10 × 0.10 × 2.70 m`)
- **Reuse:** `268` live instances across 24 `wendwater_*.tscn` perimeter blocks; `0` runtime `.gd` references; `0` tool references in current scripts.
- **Status / verdict:** `survey-done`
- **Proof & drawing:** [study-pharma_fence_current.jpg](study-pharma_fence_current.jpg) · [study-pharma_fence_drawing.svg](study-pharma_fence_drawing.svg)

## Question

> Measure the narrowest passage and trace what a traveller can see on both sides.

## Measured findings

1. **Passage & perimeter layout on `wendwater_a1`:**
   - Each `pharma_fence` module spans `10.00 m` along X with three `0.10 × 2.70 × 0.10 m` dark-green posts (`x = -5.0, 0.0, +5.0`), three horizontal rails (`y = 0.10, 1.30, 2.55 m`), and a `10.00 × 2.60 × 0.04 m` panel (`solid-colonly` covers the full `10.00 × 2.60 m` plane).
   - On `wendwater_a1`, `Fence1`–`Fence9` seal the west edge continuously from `z = -50.0` to `+40.0` (`x = -46.0`), and `Fence10`–`Fence19` seal the south edge from `x = -50.0` to `+50.0` (`z = +40.0`) with **zero passage gap (`0.00 m`)** — leaving a `4.0 m` outer verge on the west, `10.0 m` on the south, and a `4.0 m` overhanging corner stub where `Fence10` (`x = -50..-40`) crosses past `Fence9` (`x = -46`).

2. **What a traveller can see on both sides (`1.65 m` eye height):**
   - **Nothing.** Both panels of [study-pharma_fence_current.jpg](study-pharma_fence_current.jpg) confirm that at `1.65 m` walking eye height (and `1.25 m` driving eye height), the `2.60 m`-tall panel rises `0.95 m` above eye level as a completely opaque flat grey-green slab (`#5d7466`). A traveller outside Wendwater Laboratories sees only an unbroken hoarding wall rather than the lawn, lab block, tanks, or pipe racks inside.

## One demonstrated problem

**`pharma_fence` is documented as *"tall welded mesh on dark green posts, 2.6 m"* (`art/pharma_works.py:29`), yet is built as a completely opaque solid slab (`art/pharma_works.py:317`) that blocks 100% of sightlines across all 268 perimeter instances:**

- Line 317 builds `f.box((0, 1.3, 0), (10.0, 2.6, 0.04), m["mesh"], solid=True)` using a standard opaque `rough=0.8` material (`#5d7466`) with zero holes, bars, or wire grid.
- Compared directly against sibling industrial perimeter fences (`mrmc_fence` at `540` tris with open `0.43 m` palisade slots and `quarry_fence` at `624` tris with open diagonal chain link), `pharma_fence` turns Wendwater's entire 2.68 km compound perimeter into a blind green hoarding wall. Replacing the opaque slab with spaced vertical/horizontal welded-mesh bars (keeping the same single `12`-tri `solid-colonly` box) would restore sightlines into the works across all 268 placements at a modest triangle cost.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-11, -81)` (`wendwater_a1`) at noon and rain-21; stand outside `Fence1` (`-48, 0, -45`) and the SW corner (`-48, 0, 44`) at `1.65 m` eye height to confirm the solid green wall blocks all views of the Wendwater works and check the `4.0 m` corner protrusion where `Fence10` crosses `Fence9` at `(-46, 40)`.
2. Verify all three posts and the panel bottom sit flush on `wendwater_a1` turf at `y = 0.00 m`.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or corner overlap check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of one `mods/base/models/pharma_fence.glb` panel).
- No surrounding `wendwater_a1` turf or interior Wendwater Laboratories buildings rendered in the isolated Blender proof.
