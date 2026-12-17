# Study: `kit_farm_stand` — Roadside farm produce stand (`oxgate_edge_s4`)

- **Reserve key:** `study-kit_farm_stand` (`staging/gemini/reserve.csv` row 25)
- **Site verified in `mods/base/maps/region.json`:** cell `(-61, 85)` → `base:oxgate_edge_s4` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_edge_s4.tscn` · node `Buildings/FarmStand` · `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 22.0, 0, -38.0)` (rotated `180°` so local `+Z` front counter, `sign_panel`, and solar card reader face due North `-Z` toward the roadside edge)
- **Source blob:** `4e976568735a4860175627d2fbb40fe57c10c351` (`art/kit_farm_stand.py`)
- **Built asset:** `mods/base/models/kit_farm_stand.glb` (`29,144 B`, `360` tris: `kit_farm_stand` `348` tris / 14 surfaces, `solid-colonly` `12` tris / 1 surface; bbox `3.12 × 1.74 × 2.53 m`)
- **Reuse:** `1` live instance (`oxgate_edge_s4.tscn`); `0` runtime `.gd` references; `1` layout generator reference (`tools/make_oxgate_edge.py:82`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_farm_stand_current.jpg](study-kit_farm_stand_current.jpg) · [study-kit_farm_stand_drawing.svg](study-kit_farm_stand_drawing.svg)

## Question

> Compare the road silhouette with the path edge and measure one point of contact with the ground.

## Measured findings

1. **Road silhouette vs. path edge on `oxgate_edge_s4`:**
   - Placed at `(22.0, 0, -38.0)` facing North (`-Z`), `FarmStand` stands `6.25 m` east of the `3.50 × 42.0 m` gravel farmhouse `Drive` (`x = 12.25..15.75, z = -43.0..-1.0`) and `12.0 m` east of `Mailboxes` (`10.0, 0, -40.0`), right beside the north road verge with zero tree obstruction (the nearest pine/oak scatters sit well south at `z >= -28 m`).
   - **Road silhouette:** unmistakable low-slung `3.12 m`-wide sloped corrugated-tin roof (`+2.48..+2.53 m` at the road-facing front eave dipping to `+1.96 m` at the back), framing the blank cream hand-painted `sign_panel` price board (`2.14 × 0.32 m` at `y = 1.87..2.29 m`), open counter bay (`0.91..1.87 m`), golden-yellow sweet corn and orange/green squash crates, and the distinctive dark-green steel honour box with its zip-tied 2030 contactless card reader (`led_cyan` strip) and tilted small solar panel.
   - **Path edge & operating height:** the front counter edge sits at `z = +0.49 m` local (`block z = -38.49 m`), `0.29 m` inboard of the overhanging front tin roof drip line (`z = +0.78 m`), and at `0.91 m` waist height (`1.02 m` tap reader height). The ground-level squash crate (`0.60 × 0.44 × 0.24 m` at `local x = -0.88, z = +0.72`, non-colliding) tucks inside the west roof drip line, leaving the central and east counter/honour-box front completely open to approaching shoppers.

2. **Measured point of contact with the ground:**
   - **Front-east timber post (`local x = +1.22, z = +0.39` → block `(20.78, 0.00, -38.39)`):** `0.09 × 0.09 m` square post runs continuously from exact grade **`y = 0.00 m`** to `y = 2.38 m` (`art/kit_farm_stand.py:89`). All four corner posts, the `2.56 × 0.86 m` plank counter body (`y = 0.00..0.85 m`, single `solid-colonly` box `2.72 × 0.91 × 0.98 m`), and the front-west ground squash crate (`y = 0.00..0.24 m`) seat flush on `y = 0.00 m` with zero gap.
   - Visual inspection of [study-kit_farm_stand_current.jpg](study-kit_farm_stand_current.jpg) confirms every crate, squash, corn cob, zip-tie strap, solar bracket, and roof header connects solidly with zero floating geometry or z-fighting.

## One thing worth keeping

Keep `kit_farm_stand` unchanged: in just `360` triangles with a clean counter-only collider, its sloped tin silhouette, blank `sign_panel`, grounded produce crates, and zip-tied 2030 solar contactless reader on the honour box read sharply from both road speed and arm's reach.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-61, 85)` (`oxgate_edge_s4`) at noon and rain-21; approach along the north road edge past `Mailboxes` (`10, 0, -40`) and the gravel `Drive` (`14, 0, -38`) to `FarmStand` (`22, 0, -38`) to confirm the sloped tin roof, `sign_panel`, and cyan LED read clearly and all four post feet sit flush on the `land_ground` turf.
2. Walk flush against the counter front to verify `solid-colonly` stops cleanly at the `2.72 × 0.98 m` counter box without snagging on the overhanging tin roof (`y >= 1.96 m`).

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive collision check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_farm_stand.glb`).
- No surrounding `oxgate_edge_s4` grass slope, gravel `Drive`, `Mailboxes`, or `Farmhouse` rendered in the isolated Blender proof.
