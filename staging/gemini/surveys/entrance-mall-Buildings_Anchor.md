# City-block public entrance survey: `entrance-mall-Buildings_Anchor`

- **Post-index city-block pass (`RESERVE.md`):** block `mall` · entrance node `Buildings/Anchor` · model `mall_anchor`
- **Verified placement:** `block:mall` · scene `mods/base/blocks/mall.tscn`
- **Source:** `art/mall.py` (blob `67b4cb77`) · GLB `mods/base/models/mall_anchor.glb` (`75596` bytes, `1248` tris, bbox `24.20 × 11.40 × 25.83 m`)
- **Status:** `keep` · **Next eligible key:** `entrance-mall-Buildings_Units`
- **Proof views:** [`entrance-mall-Buildings_Anchor_current.jpg`](entrance-mall-Buildings_Anchor_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`entrance-mall-Buildings_Anchor_drawing.svg`](entrance-mall-Buildings_Anchor_drawing.svg)

## Entrance & route measurement
- **Approach & sightlines (street / seated driver `1.20 m` / pedestrian `1.65 m`):** Parking-lot approach (+Z at z=+12.0 m) beneath the raised MART neon panel through four bollards into the 24.0 x 24.0 m walk-in anchor store.
- **Tightest clearance & ground contact:** 3.00 m wide open doorway centered inside an 8.00 m glazed entrance front behind four grounded bollards, linking internally through the east wall passage to `mall_hall`.

## Finding
- Worth keeping: clear blue-band anchor frontage with barrier-free 3.00 m doorway, grounded bollards, and clean internal link to the mall hall.

## Matching Godot in-game check
- Walk from the lot into `Anchor` in `mall.tscn` at eye height (1.65 m) and confirm the east passage aligns cleanly with `mall_hall`.

## Missing evidence
- Missing: Godot live seam check where `mall_anchor` east wall meets `mall_hall` west wall.
