# Design Sheet: `stanehollow_mason_shed` (1865 Stanehollow Stone-Cutters' Dressing Shed)

## Already there (Stanehollow)
- **Models (`art/data/stanehollow_*.json`, 17 files; `art/data/stone_*.json`, 13 files)**: `stanehollow_bakehouse`, `stanehollow_borg_forge`, `stanehollow_crusher_house`, `stanehollow_depot`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_institute`, `stanehollow_lime_kiln`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_schoolhouse`, `stanehollow_stone_sawmill`, `stanehollow_store`, `stanehollow_tea_hut`, `stanehollow_village_hall`, `stanehollow_weighbridge`; `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall`, `stone_manse`, `stone_office`, `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`.
- **Canonical lore (`mods/base/lore/city.md:647-664`)**: Stanehollow is a limestone quarry village whose company cut stone for cottages, civic rows, lintels, quoins, and chapel headstones. While gang-sawing (`stanehollow_stone_sawmill`) and aggregate crushing (`stanehollow_crusher_house`) exist, no hand-dressing **Stone-Cutters' & Masons' Shed** exists yet.

## Why it exists
Built by the Stanehollow Stone Company in 1865 between the sawmill and the loading siding as a sheltered open-fronted banker shed where stonecutters hand-dressed ashlar blocks, window sills, bridge copings, and village monuments out of the rain, using a travelling monorail chain hoist to swing blocks straight onto yard wagons.

## Footprint, doors, bays & parts
- **Overall footprint**: `18.20 m` wide (X, `16.40 m` stone shed `x = -8.20 .. +8.20 m` plus `1.40 m` east projecting steel monorail hoist beam and `0.40 m` west stone hearth chimney) × `9.20 m` deep (Z, `z = -4.40 .. +4.80 m` including overhanging slate eaves) × `7.65 m` tall to west stone chimney (`6.95 m` glazed ridge skylight).
- **Enclosed west Master Mason's cubby (`x = -8.20 .. -4.20 m`)**: Coursed grey quarry-limestone walls with pale dressed corner quoins, step-free open `+Z` doorway (`1.30 × 2.25 m`), glazed yard window overlooking the banker floor, interior stone-cutting pattern bench, and exterior tapered quarry-stone forge/hearth chimney stack on the `-X` gable.
- **Open 3-bay Stone-Cutters' Arcade (`x = -4.20 .. +8.20 m`)**: Step-free flagstone yard floor (`y = 0.04 m`), solid coursed quarry-limestone rear (`-Z`) and east (`+X`) walls, and a wide open `+Z` front carried on four heavy timber columns with diagonal knee braces (`3.65 m` clear vertical bay entry).
- **Signature features**:
  - **Travelling yellow-and-black steel I-beam monorail hoist (`y = 3.70 m`)** running the full length of the dressing shed and cantilevering `1.40 m` out through an open east gable notch with a steel chain trolley suspending a freshly dressed limestone block.
  - Raised continuous glazed ridge clerestory skylight pouring daylight onto three heavy oak banker trestles loaded with half-carved pale limestone lintels, coping stones, and a blank arched stone tablet, plus stacked dressed ashlar pallets along the rear wall and hanging enamel work lamps.
- **Signs (blank)**: Blank dark-slate framed timber yard sign board (`sign_panel`, `4.40 × 0.56 m`) centered over the `+Z` arcade eave beam (zero text on faces).
- **Parts & collision**: 2 parts (`stanehollow_mason_shed` + `solid-colonly`), target `<= 4,500` triangles.

Next: `art/stanehollow_mason_shed.py`.
