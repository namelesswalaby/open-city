# Stanehollow Quarry Stone Sawmill (`stanehollow_stone_sawmill`)

## Already there
- **Existing models (`mods/base/models/`)**:
  - `stone_*` (13): `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall` (Quarrymen's Institute), `stone_manse`, `stone_office` (quarry company office), `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`.
  - `stanehollow_*` (12): `stanehollow_borg_forge`, `stanehollow_depot`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_lime_kiln`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_schoolhouse`, `stanehollow_store` (HOLD), `stanehollow_tea_hut`, `stanehollow_village_hall`.
  - `quarry_*` (11): `quarry_crusher`, `quarry_fence`, `quarry_gates`, `quarry_lorry`, `quarry_magazine`, `quarry_platform`, `quarry_shed`, `quarry_shelter`, `quarry_sign`, `quarry_slip`, `quarry_workshop`.
- **Lore (`mods/base/lore/city.md:167, 645-663`)**: Stanehollow is the Merrock quarry village whose dressed limestone ashlar blocks, lintels, and coping built the city. No steam gang-saw stone-dressing mill exists yet.

## Why it exists
An 1884 Merrock Stone Company steam gang-saw mill standing beside the quarry yard — where raw limestone blocks dragged off the pit floor are sawn into smooth building ashlar, lintels, and flagstone slabs under an open-sided heavy-timber cutting shed powered by an attached brick steam-boiler house.

## Size and layout
- **Overall bounds**: ~`17.4 × 11.4 × 9.9 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` open stone-cutting yard front, `-Z` quarry-bank rear.
- **West Brick Steam-Boiler & Engine House (`x = -8.2..-3.4`, `z = -4.2..+2.8`, `4.8 × 7.0 m`)**:
  - Coursed quarry-stone plinth (`y = 0.04..1.05 m`) + heritage dark-red brick engine-house walls (`eaves y = 4.20 m`) with iron-mullioned arched-lintel windows, pitched Welsh-slate gable roof (ridge along Z), a massive external black cast-iron **steam flywheel** (`2.6 m` diameter) spinning beside the cutting bay with drive-belt shafting, and a towering tapered iron-banded red-brick **boiler smokestack** on the rear-west corner rising to `y = 9.90 m`!
- **Open-Sided Heavy-Timber Gang-Saw Cutting Mill (`x = -3.4..+8.2`, `z = -4.2..+3.6`, `11.6 × 7.8 m`)**:
  - Open `+Z` front and `+X` east sides carried on stout braced timber bents over dressed limestone plinth pads, solid coursed quarry-limestone rear wall (`-Z`), pitched Welsh-slate gable roof (ridge along X at `y = 6.35 m`) crowned by a raised glazed steel-and-timber **clerestory daylight lantern** (`y = 6.10..7.25 m`).
  - **Walkable Cutting Floor (`FLOOR_Y = 0.04 m`)**: narrow-gauge steel trolley tracks running straight through from east yard (`+X`) into the saw frame, an unmistakable heavy-timber & cast-iron **reciprocating multi-blade stone gang-saw frame** suspended over a huge pale cut-limestone block perched on a wheeled iron quarry trolley, wooden sand-and-water slurry hopper box above the blades, overhead yellow-and-iron traveling **bridge hoist beam**, and neat yard stacks of freshly sawn dressed ashlar blocks & stone slabs on timber skids!

## Signs (blank)
- `sign_panel` 1: `4.20 × 0.48 m` dark-iron-framed fascia board centered along the `+Z` open cutting-bay eaves beam (`y = 4.18 m`).
- `sign_panel` 2: `1.40 × 0.42 m` timber yard-rules / safety board mounted on the `+Z` brick boiler-house front wall.

## Parts and checks
- **2 parts**: `stanehollow_stone_sawmill` (visual mesh) + `solid-colonly` (boiler-house walls, rear stone wall, timber cutting-bay posts, gang-saw frame & stone block, stacked stone slabs, smokestack & roofs).
- **Views to check**: front (`+Z`) brick boiler house with `9.90 m` tapered smokestack & iron flywheel, open timber gang-saw cutting bay revealing multi-blade saw frame slicing a giant limestone block on rails, clerestory skylight monitor, stacked sawn ashlar slabs, and blank signboards; back (`-Z`) quarry-stone rear wall, brick boiler house windows & rear door, smokestack, and clerestory roof.
