# Reserve visual planning study: `oxgate_mall`

## Verified placement & source
- **Reserve row:** `#137` · `study-oxgate_mall`
- **Anchor:** cell `-62,82` (`mods/base/maps/region.json` → `base:oxgate_mall_b2`, `turn 0`), node `Mall` in [oxgate_mall_b2.tscn](../../../mods/base/blocks/oxgate_mall_b2.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 40.0, 0, 45.0)` (unturned on the `240 × 110 m` mall superblock; `+Z` South faces Maple St & water tower, `-Z` North faces Court St car park)
- **Source script:** [art/oxgate_mall.py](../../../art/oxgate_mall.py) (blob `cd797a2d`)
- **Reuse:** `1` live instance (`oxgate_mall_b2.tscn`); referenced by `tools/make_oxgate_hospital.py:94` and `tools/plan_oxgate_crossroads.py:219`.
- **Measured mesh (`mods/base/models/oxgate_mall.glb`):** `15,096` triangles (`10,056` seen, `5,040` `solid-colonly`), `832,880` bytes, bounds `240.44 × 16.97 × 110.48 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Four cardinal public portals — North & South glazed entrance pavilions (`4.80 × 3.20 m` open portals into `12.0 m`-wide entry galleries leading straight to the `44 × 40 m` skylit central food-court atrium), plus West & East department-store anchor entrances (`4.20 × 3.20 m` portals linked to the `16.0 m`-wide mall concourses via `10.0 × 4.6 m` anchor openings). Four recessed lorry docks (`4.60 × 4.20 m`) sit cleanly at the outer flanks (`x = ±56`).
- **Tightest clearance at human height (`1.75 m`):** `3.20 m` wide × `2.80 m` high at each of the `20` walk-in ground-floor inline storefronts (`4.20 × 3.20 m` at anchor entrances; `4.80 × 3.20 m` at main North/South mall portals) — generous retail circulation far exceeding the `0.70 × 1.80 m` player.

## Worth keeping (`keep`)
Impressive, cohesive regional shopping-mall superblock: contrasting buff-precast West Anchor (`13.20 m`) and russet-brick East Anchor (`12.80 m`), `16.40 m` raised central glass skylight lantern over the food court, recessed four-sided entrances with blank `sign_panel` boards, and `20` walk-in ground-floor shops — all cleanly grounded on a `0.04 m` flush slab with zero visible structural flaws ([study-oxgate_mall_current.jpg](study-oxgate_mall_current.jpg)).

## Godot in-game check
Walk from the South Maple Street car park (`-62,82`, `oxgate_mall_b2`) straight through the `4.80 × 3.20 m` South entrance pavilion into the central skylit food court and down both `16 m` concourses to the West & East department anchors at `1.65 m` eye height.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_mall_current.jpg](study-oxgate_mall_current.jpg)), measured `240 × 110 m` concourse plan & skylight section ([study-oxgate_mall_drawing.svg](study-oxgate_mall_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime walkthrough of all 20 inline shop interiors and lighting in cell `-62,82`.
