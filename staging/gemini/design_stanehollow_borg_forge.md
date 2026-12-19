# Stanehollow Borg Forge & Wagon Works (`stanehollow_borg_forge`)

## Already there
- **Existing models (`mods/base/models/`)**:
  - `stone_*` (13): `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall`, `stone_manse`, `stone_office`, `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`.
  - `stanehollow_*` (10): `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_lime_kiln`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_schoolhouse`, `stanehollow_store` (HOLD), `stanehollow_tea_hut`, `stanehollow_village_hall`.
  - `quarry_*` (11): `quarry_crusher`, `quarry_fence`, `quarry_gates`, `quarry_lorry`, `quarry_magazine`, `quarry_platform`, `quarry_shed`, `quarry_shelter`, `quarry_sign`, `quarry_slip`, `quarry_workshop`.
- **Lore (`mods/base/lore/city.md:183-195`)**: In 1908 Swedish smith Sven Borg set up a forge by the Old Hole in Stanehollow and built iron-banded quarry tubs, carts, and wagons before expanding to lorries in 1934 and Borg pickups in 1961. No Borg forge or blacksmith works exists yet.

## Why it exists
The 1908 founding birthplace of Borg vehicles in Stanehollow: a heavy quarry-limestone blacksmith forge hall with a towering exterior hearth chimney and an attached open timber wagon-wright's lean-to where iron-banded quarry tubs and wheels were assembled beside the Old Hole.

## Size and layout
- **Overall bounds**: ~`15.4 × 10.6 × 8.8 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` cobbled forge yard & wagon-bay front, `-Z` quarry-bank rear.
- **Quarry-limestone Forge Hall (west/center, `x = -6.2..+2.2`, `z = -3.6..+2.6`, `8.4 × 6.2 m`)**:
  - Coursed grey quarry-limestone walls (`0.38 m` thick, eaves `y = 3.85 m`) with alternating dressed limestone corner quoins, pitched Welsh-slate gable roof (ridge along X at `y = 5.95 m`) crowned by a centered louvered timber-and-slate smoke monitor (`y = 5.80..6.85 m`).
  - **Massive West Forge Chimney (`x = -7.0..-6.1`, `z = -1.6..+0.6`)**: stepped battered stone breastwork (`y = 0.00..4.80 m`) tapering into an iron-banded red-brick forge flue rising to `y = 8.80 m` with stone cap.
  - **Walkable Forge Interior (`FLOOR_Y = 0.04 m`)**: wide open `3.20 × 2.85 m` double wagon-bay timber doorway on `+Z` (`x = -3.6..-0.4`) with heavy oak plank doors pinned outward on wrought-iron strap hinges, plus an open rear service door (`-Z`, `1.20 × 2.20 m`) and multi-pane iron-framed smithy windows.
  - Inside: massive brick-and-stone blacksmith hearth along the west wall with a glowing red-orange coal bed, tapered iron smoke hood & hanging timber-and-leather bellows, cast-iron anvil bolted to a thick oak stump in the center of the floor, water-filled timber slack tub, iron stock rack, and heavy smith's workbench.
- **Open East Timber Wagon-Wright's Shed (`x = +2.2..+7.4`, `z = -2.8..+2.6`, `5.2 × 5.4 m`)**:
  - Open-fronted (+Z) heavy timber post-and-brace lean-to roofed in Welsh slate sloping from `y = 4.25 m` against the forge gable down to `y = 3.15 m` on the east, with solid limestone rear wall (`-Z`) and timber board east half-wall.
  - Shelters a half-built **iron-banded oak quarry tub** perched on timber trestles, stacked iron-tyred wooden wagon wheels leaning against the stone wall, and an iron-hooped timber tyre-quenching trough outside in the cobbled front yard (`+Z`).

## Signs (blank)
- `sign_panel` 1: `3.40 × 0.44 m` wrought-iron-bracketed painted-timber fascia signboard centered above the main `+Z` wagon-bay doorway (`y = 3.38 m`).
- `sign_panel` 2: `1.05 × 0.65 m` hanging wrought-iron trade sign suspended from a scrolled iron wall bracket on the front-east stone corner pier (`x = +2.2, z = +3.1`).

## Parts and checks
- **2 parts**: `stanehollow_borg_forge` (visual mesh) + `solid-colonly` (forge walls with open wagon-bay & rear doors, hearth/anvil/bench colliders, wagon-shed posts/roof, and tub trestle).
- **Views to check**: front (`+Z`) wide open wagon-bay doors revealing glowing forge hearth & anvil inside, west stepped stone/brick chimney, ridge smoke monitor, east wagon-wright's lean-to with iron-banded quarry tub, front yard quenching trough & iron tyres, and both blank `sign_panel`s; back (`-Z`) quarry-stone masonry, rear door, stone gable, and chimney taper.
