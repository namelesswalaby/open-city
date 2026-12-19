# Stanehollow Branch Stone Depot (`stanehollow_depot`)

## Already there
- **Existing models (`mods/base/models/`)**:
  - `stone_*` (13): `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall` (Quarrymen's Institute), `stone_manse`, `stone_office` (quarry company office), `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`.
  - `stanehollow_*` (11): `stanehollow_borg_forge`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_lime_kiln`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_schoolhouse`, `stanehollow_store` (HOLD), `stanehollow_tea_hut`, `stanehollow_village_hall`.
  - `quarry_*` (11): `quarry_crusher`, `quarry_fence`, `quarry_gates`, `quarry_lorry`, `quarry_magazine`, `quarry_platform`, `quarry_shed`, `quarry_shelter`, `quarry_sign`, `quarry_slip`, `quarry_workshop`.
  - **Existing rail ramp/halt scripts**: `art/stanehollow_station.py` builds `station_ramp.glb` (10 m stone ramp for the branch halt) and `art/stanehollow_quarry_station.py` builds `quarry_platform`/`quarry_shelter`. No full enclosed quarry-stone depot building & stone-loading jib crane dock exists yet.
- **Lore (`mods/base/lore/city.md:656-663`)**: *"Civic: Stanehollow (1868)... The station is at the top of the hill and the village at the bottom. The line was laid for the stone, to the pit's level; the passengers were an afterthought."*

## Why it exists
The 1868 Stanehollow Branch-Line Stone Depot & Quarry Loading Dock at the top of Station Street — an enclosed dressed quarry-limestone ticket & freight house paired with a heavy stone loading dock and hand-cranked quarry jib crane for shipping cut ashlar limestone blocks down the branch line.

## Size and layout
- **Overall bounds**: `21.00 × 11.77 × 7.67 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` Station Street village approach, `-Z` quarry branch trackside platform & stone-loading dock.
- **Raised Flagged Limestone Platform (`x = -10.2..+2.0`, `z = -4.8..-1.8`, `y = 0.48 m`)**:
  - Dressed limestone coping edge facing `-Z`, gentle sloped west access ramp, flanking Victorian cast-iron platform lamps clear of the canopy roof, under-canopy pendant globes, slatted oak waiting benches, and a grounded freestanding running-in nameboard (`sign_panel` 2).
- **Quarry-Limestone Depot House (`x = -8.2..+2.0`, `z = -1.8..+3.8`, `10.2 × 5.6 m`)**:
  - Coursed grey quarry limestone (`0.38 m` thick) with alternating dressed quoins, split Welsh-slate gable roof, paired stone gable chimneys with terracotta pots, projecting `+Z` entrance gable porch over a walkable sloped stone ramp (`sign_panel` 1), and `-Z` bracketed Welsh-slate trackside canopy with scalloped cream valance.
  - **Walkable Ticket & Waiting Room (`DECK_Y = 0.48 m`)**: open `+Z` and `-Z` railway-green doorways, oak ticket & parcel counter, cast-iron potbelly coal stove with flue, waiting benches, and blank timetable notice board (`sign_panel` 3).
- **East Dressed-Stone Loading Dock & 7.67 m Quarry Jib Crane (`x = +2.0..+8.2`, `z = -4.6..+2.6`, `y = 1.08 m`)**:
  - Walkable east sloped cart ramp, stacked iron-strapped cut-limestone ashlar quarry blocks, and a towering `7.67 m` hand-cranked heavy-timber & wrought-iron quarry jib crane with winding drum, diagonal backstays, and chain hook swinging out over the branch track.

## Signs (blank)
- `sign_panel` 1: `3.40 × 0.44 m` forest-green-framed depot nameboard centered over the `+Z` entrance gable.
- `sign_panel` 2: `2.42 × 0.46 m` freestanding trackside running-in nameboard grounded beside the west ramp.
- `sign_panel` 3: `1.04 × 0.76 m` blank timetable notice board mounted beside the `+Z` doorway.

## Parts and checks
- **2 parts**: `stanehollow_depot` (visual mesh) + `solid-colonly` (depot walls with open front & platform doors, platform & sloped ramps, freight dock, jib crane mast, canopy posts & roof).
- **Views to check**: front (`+Z`) Station Street depot with gable porch, stepped entry ramp, paired chimneys, and east jib-crane stone dock; back (`-Z`) trackside canopy with scalloped valance, flanking platform lamps clear of roof, running-in nameboard, and crane over track.
