# `stanehollow_pump_house` — 1864 Stanehollow Quarry Steam Drainage Pump House

**Town**: Stanehollow (Pit rim beside the deep limestone workings & Old Hole)  
**Round**: Standing List Round 24 (3/4)  
**Canonical lore**: `mods/base/lore/city.md:647-671` — Stanehollow's deep thirty-metre limestone workings require continuous groundwater drainage pumping alongside `stanehollow_crusher_house`, `stanehollow_lime_kiln`, and `stanehollow_stone_sawmill`.

## Already there

Checked `art/data/stanehollow_*.json` (23 models) and `art/data/stone_*.json` (13 models), plus `mods/base/lore/city.md`:

- **Existing Stanehollow quarry industrial models**: `stanehollow_crusher_house`, `stanehollow_lime_kiln`, `stanehollow_mason_shed`, `stanehollow_old_hole_halt`, `stanehollow_signal_box`, `stanehollow_stone_sawmill`, `stanehollow_weighbridge`, `stanehollow_wheelwright`.
- **Gap filled**: No steam drainage engine house or quarry boiler smokestack exists among Stanehollow's 36 models.

## Why it exists

Gives Stanehollow's pit rim a vertical Victorian industrial landmark readable from across the quarry: a tall dressed-quoin limestone engine house, attached coal boiler lean-to with coal bunker, a `13.6 m` stone-and-brick boiler smokestack, exterior cast-iron discharge pump pipes pouring into a stone outfall trough, and a walkable engine hall displaying a `3.2 m` red cast-iron steam flywheel.

## Size & siting

- **Overall footprint**: ~`14.8 × 11.4 × 13.7 m` (`x = -7.40 .. +7.40 m`, `z = -4.60 .. +6.80 m`, `y = 0.00 .. 13.70 m`).
- **Orientation**: `+Z` faces the quarry pit rim (cast-iron discharge pipes pouring into a stone water-outfall launder trough, open engine-house door, coal bunker, blank carved stone company tablet); `-Z` faces the quarry lane with an open rear maintenance door.
- **Three joined masses**:
  - Tall limestone engine house (`7.40 × 7.40 m`, eaves `y = 6.40 m`, Welsh-slate ridge `y = 8.75 m`).
  - East coal boiler lean-to (`4.00 × 6.60 m`, slate shed roof `y = 4.65 -> 3.35 m`) with front coal bunker.
  - West tapered stone-and-brick boiler smokestack (`13.60 m` tall) tied into the engine house by a stone flue breech.

## Access, doors & interior

- **Step-free walk-through engine hall (`+Z` / `-Z`)**: Flush `0.06 m` flagstone floor throughout; open `1.40 × 2.40 m` front dressed-stone doorway (`+Z`) and open `1.40 × 2.30 m` rear doorway (`-Z`) with swung-open dark-green timber doors.
- **Steam pumping engine interior**: Heavy dressed-stone engine bed supporting a gleaming `3.20 m` crimson-red & iron cast-iron spoked flywheel, vertical iron steam cylinder, brass governor/pressure manifold, dark-iron safety guardrails, and hanging enamel shop lamps.
- **Exterior outfall & coal yard**: Twin thick flanged cast-iron pump standpipes emerging from the `+Z` front wall into a stone water-outfall launder trough (`water`), plus a timber-walled bunker heaped with dark coal outside the east boiler wing.

## Signs (blank `sign_panel`)

- **Carved limestone engine-house tablet**: `2.20 × 0.56 m` blank `sign_panel` in a dressed-limestone surround centered high on the `+Z` front wall (`y = 5.45 .. 6.01 m`).

## Parts & materials

- **Two parts**: `stanehollow_pump_house` (visible mesh) + `solid-colonly` (engine house walls leaving `+Z`/`-Z` doors open, boiler lean-to, smokestack & flue, stone outfall trough, coal bunker, interior flywheel/engine bed, floor slab).
- **Role palette**: `stone` / `stone_dark` (coursed grey quarry limestone engine house, boiler wing & stack pedestal), `stone_dressed` (alternating quoins, window lintels, engine bed & stack cornice), `flags` (worn flagstone floor & apron), `brick` (tapered upper boiler smokestack shaft), `slate` (Welsh-slate main gable & boiler shed roofs), `iron` (cast-iron discharge pipes, steam cylinder, flywheel hub, guardrails & coal-chute door), `engine_red` (gleaming crimson-painted cast-iron flywheel rim & spokes), `brass` (steam pressure manifold & governor), `coal` (heaped dark quarry coal in boiler bunker), `water` (flowing drainage water in stone outfall trough), `timber_dark` (coal bunker walls & hoist beam), `green` (swung-open doors & tall window frames), `glass` (tall multi-pane industrial engine windows), `lamp` (hanging enamel engine-room lamps), `sign_panel` (blank carved stone company tablet).
