# `stanehollow_wheelwright` — 1852 Stanehollow Quarry Wagon & Wheelwright's Shop

**Town**: Stanehollow (The Cross / Quarry Approach — heavy stone-wagon & wheel repair shop)  
**Round**: Standing List Round 22 (3/4)  
**Canonical lore**: `mods/base/lore/city.md:647-664` — quarrymen's stone village hauling heavy dressed limestone blocks from the pit to the branch station (companion workshop to `stone_wagon`, `stanehollow_borg_forge`, and `stanehollow_mason_shed`).

## Already there

Checked `art/data/stanehollow_*.json` (21 models) and `art/data/stone_*.json` (13 models), plus `mods/base/lore/city.md`:

- **Existing Stanehollow craft / quarry models**: `stanehollow_borg_forge`, `stanehollow_crusher_house`, `stanehollow_garage`, `stanehollow_lime_kiln`, `stanehollow_mason_shed`, `stanehollow_stone_sawmill`, `stanehollow_weighbridge`, `stone_wagon`.
- **Gap filled**: Stanehollow has a blacksmith/auto forge (`stanehollow_borg_forge`) and stone-cutters' shed (`stanehollow_mason_shed`), plus the `stone_wagon` vehicle prop, but no dedicated 1850s wheelwright & wainwright's workshop where heavy timber stone-wagon wheels are spoked, hooped, and repaired.

## Why it exists

Gives Stanehollow's quarry trade an authentic pre-motor craft building with an unmistakable silhouette: coursed grey quarry-limestone workshop with a wide open wagon bay, timber lean-to wheel-tyring shed housing a circular iron hooping plate and water quench trough, brick tyre-hearth chimney, and spoked wooden wagon wheels leaning outside.

## Size & siting

- **Overall footprint**: ~`15.2 × 10.6 × 7.8 m` (`x = -7.50 .. +7.70 m`, `z = -4.60 .. +6.00 m`, `y = 0.00 .. 7.80 m`).
- **Orientation**: `+Z` is the road/yard front (wide open drive-in wagon bay with swung-open green doors, shop door, leaning spoked wheels, hanging corner sign & bay fascia); `-Z` is the rear timber-yard drive-through exit (`2.60 × 2.60 m` open portal).
- **Two joined masses**: `11.40 × 8.40 m` coursed quarry-limestone main shop (`x = -7.20 .. +4.20 m`, eaves `y = 3.85 m`, Welsh-slate ridge `y = 6.55 m`) + `3.20 × 7.60 m` open timber-framed east wheel-tyring lean-to shed (`x = +4.20 .. +7.40 m`) with a brick tyre-hearth chimney (`y = 7.75 m`).

## Access, doors & interior

- **Step-free drive-through wagon bay (`+Z` / `-Z`)**: Flush `0.06 m` flagstone floor throughout; open `3.60 × 3.20 m` `+Z` wagon portal flanked by swung-open X-braced green timber doors, and open `2.60 × 2.60 m` `-Z` rear timber-yard portal.
- **Craftsman's entry (`+Z`, `x = +1.90 m`)**: Step-free open `1.12 × 2.18 m` shop doorway next to a broad 12-pane timber workshop window.
- **Interior & east tyring yard**: Heavy oak wagon undercarriage & axle on saw-horses in the drive bay, spoked wooden wheel on a timber stool, oak workbench & seasoned ash-plank rack along the east wall, glowing enamel shop lamps, and under the east timber lean-to: circular iron wheel-tyring plate holding a spoked wheel, brick hoop-heating hearth, and timber quench trough.

## Signs (blank `sign_panel`)

- **Wagon-bay lintel signboard**: `3.60 × 0.50 m` blank `sign_panel` framed in dark forest-green over the `+Z` drive-in wagon bay.
- **Hanging iron-bracketed shop sign**: `1.10 × 0.68 m` double-sided blank `sign_panel` suspended from a wrought-iron scroll bracket near the front-east corner (`x = +3.90, z = +4.85 m`).

## Parts & materials

- **Two parts**: `stanehollow_wheelwright` (visible mesh) + `solid-colonly` (stone walls leaving `+Z` bay/shop & `-Z` rear doors open, east lean-to posts & hearth, wagon saw-horses, workbench, floor slab).
- **Role palette**: `stone` / `stone_dark` (coursed Stanehollow quarry limestone walls), `stone_dressed` (pale dressed-limestone corner quoins, lintels & sills), `flags` (worn flagstone workshop & yard floor), `brick` (tyre-heating forge hearth & tapered chimney), `slate` (Welsh-slate main gable & lean-to roofs), `oak` / `oak_dark` (wagon wheels, saw-horses, workbench, lean-to timber posts & seasoned lumber stack), `green` (X-braced wagon bay doors, sash trim & sign frames), `iron` (wheel tyres, circular tyring plate, door straps, bracket & hearth hood), `water` (wheel-cooling quench trough), `glass` (multi-pane workshop windows), `lamp` (enamel hanging shop lamps), `sign_panel` (blank bay fascia & hanging shop sign).
