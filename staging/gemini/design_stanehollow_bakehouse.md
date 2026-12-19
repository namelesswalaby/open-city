# Stanehollow Stone Bakehouse (`stanehollow_bakehouse`)

## Already there
- **Existing models (`mods/base/models/`)**:
  - `stone_*` (13): `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall`, `stone_manse`, `stone_office`, `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`.
  - `stanehollow_*` (13): `stanehollow_borg_forge`, `stanehollow_depot`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_lime_kiln`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_schoolhouse`, `stanehollow_stone_sawmill`, `stanehollow_store` (HOLD), `stanehollow_tea_hut`, `stanehollow_village_hall`.
  - `quarry_*` (11): `quarry_crusher`, `quarry_fence`, `quarry_gates`, `quarry_lorry`, `quarry_magazine`, `quarry_platform`, `quarry_shed`, `quarry_shelter`, `quarry_sign`, `quarry_slip`, `quarry_workshop`.
- **Lore (`mods/base/lore/city.md:647-663`)**: Stanehollow's Cross and Station Street stone rows house quarry families who buy bread and provisions locally from the village tradesmen. No village bakehouse exists in Stanehollow yet.

## Why it exists
An 1866 quarry-limestone village bakehouse standing near The Cross or Station Street — unmistakable from the street for its projecting semicircular stone-and-brick **wood-fired beehive peel-oven dome**, tall tapered oven flue, glazed bread-shop bow window lined with golden crusty loaves, and attached east cordwood shed.

## Size and layout
- **Overall bounds**: ~`12.6 × 10.6 × 8.2 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` village-street shop front, `-Z` wood-fired peel-oven dome rear.
- **Coursed Quarry-Limestone Bakehouse Cottage (`x = -4.6..+3.2`, `z = -2.8..+2.8`, `7.8 × 5.6 m`)**:
  - Coursed grey quarry limestone (`0.36 m` thick, eaves `y = 3.55 m`) with alternating dressed limestone quoins, split Welsh-slate gable roof (ridge along X at `y = 5.65 m`), and a warm terracotta-tiled front shop awning over a projecting cream-painted **glazed bakery bow window** (`+Z`, `x = -3.8..-1.2`) displaying tiers of golden-brown crusty loaves and pies!
  - **Signature Projecting Rear Stone & Brick Beehive Peel-Oven Bulge (`-Z`, `x = -2.4..+0.8`, `z = -5.2..-2.6`)**:
    - Heavy octagonal/semicircular coursed-limestone masonry oven base (`y = 0.04..2.20 m`) crowned by a stepped dome-roofed stone-and-slate **bake-oven vault** (`y = 2.20..3.65 m`) and a tall tapered stone-and-red-brick oven chimney rising to `y = 8.20 m`!
  - **Walkable Shop & Bakehouse Interior (`FLOOR_Y = 0.04 m`)**: step-free open `1.25 × 2.25 m` bottle-green half-glazed shop door (`+Z`, `x = +0.6..+1.85`) and side wood-shed door (`+X`); flagged stone floor, oak bread counter & timber loaf racks along the west wall, flour-dusted oak kneading trough & long wooden bread peel resting beside the brick-arched **glowing wood-fired oven mouth** built into the rear (`-Z`) wall!
- **Attached East Timber Cordwood & Flour Shed (`x = +3.2..+6.0`, `z = -2.4..+2.2`, `2.8 × 4.6 m`)**:
  - Open-fronted (`+Z`) timber-and-slate lean-to with flush sloped stone rear wall (`-Z`), stacked full of split seasoned oak cordwood logs feeding the bake-oven and stacked linen flour sacks on duckboards!

## Signs (blank)
- `sign_panel` 1: `3.10 × 0.42 m` bottle-green-framed shop fascia signboard centered cleanly above the `+Z` bow-window awning & doorway (`y = 3.16 m`).
- `sign_panel` 2: `0.90 × 0.56 m` hanging wrought-iron baker's trade sign projecting from the front-west stone corner (`x = -4.65, z = +3.10`).

## Parts and checks
- **2 parts**: `stanehollow_bakehouse` (visual mesh) + `solid-colonly` (stone walls with open shop & wood-shed doors, bow window, projecting rear beehive oven & chimney, interior counter/kneading table, east cordwood shed & roofs).
- **Views to check**: front (`+Z`) quarry-stone bakehouse with glazed bow window full of golden loaves, open bottle-green shop door revealing glowing rear oven mouth & counter, east stacked cordwood shed, tall oven chimney, and both blank `sign_panel`s; back (`-Z`) unmistakable projecting octagonal stone beehive peel-oven vault, tapered brick oven stack, flush sloped east stone wall, and grounded structure.
