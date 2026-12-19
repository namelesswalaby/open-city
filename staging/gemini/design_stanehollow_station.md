# Stanehollow Branch Station (`stanehollow_station`)

## Already there
- **Existing models (`mods/base/models/`)**:
  - `stone_*` (13): `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall` (Quarrymen's Institute), `stone_manse`, `stone_office` (quarry company office), `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`.
  - `stanehollow_*` (11): `stanehollow_borg_forge`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_lime_kiln`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_schoolhouse`, `stanehollow_store` (HOLD), `stanehollow_tea_hut`, `stanehollow_village_hall`.
  - `quarry_*` (11): `quarry_crusher`, `quarry_fence`, `quarry_gates`, `quarry_lorry`, `quarry_magazine`, `quarry_platform`, `quarry_shed`, `quarry_shelter`, `quarry_sign`, `quarry_slip`, `quarry_workshop`.
- **Lore (`mods/base/lore/city.md:656-663`)**: *"Civic: Stanehollow (1868)... The station is at the top of the hill and the village at the bottom. The line was laid for the stone, to the pit's level; the passengers were an afterthought."* No Stanehollow railway station exists yet.

## Why it exists
The 1868 Stanehollow Branch-Line Station at the top of Station Street — a rugged dressed quarry-limestone depot built primarily for shipping cut ashlar limestone blocks off the quarry branch, with a modest timber-canopied passenger waiting room tacked onto the village end as an afterthought.

## Size and layout
- **Overall bounds**: ~`20.4 × 10.6 × 7.6 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` Station Street village approach, `-Z` quarry branch trackside platform & stone-loading dock.
- **Raised Flagged Limestone Platform (`x = -10.0..+10.0`, `z = -5.0..-1.4`, `y = 0.00..0.72 m`)**:
  - Massive dressed limestone coping edge facing the branch track (`-Z`), with gentle sloped stone/timber access ramps at BOTH west (`-X`) and east (`+X`) ends so players can walk smoothly up onto the trackside platform!
  - Two Victorian cast-iron railway platform lamp posts with warm glowing glass lanterns, a cast-iron & slatted-oak station waiting bench, and a freestanding trackside station nameboard (`sign_panel` 2).
- **Quarry-Limestone Station House (west/center, `x = -8.2..+2.0`, `z = -1.8..+3.8`, `10.2 × 5.6 m`)**:
  - Coursed grey quarry limestone (`0.38 m` thick, eaves `y = 3.55 m`) with alternating dressed limestone quoins, pitched Welsh-slate gable roof (ridge along X at `y = 5.65 m`), paired stone gable chimneys with terracotta pots (`y = 6.90 m`), and a projecting timber-bracketed Welsh-slate trackside passenger canopy (`-Z`) with scalloped cream valance!
  - **Walkable Ticket & Waiting Room (`FLOOR_Y = 0.04 m` street side, stepping cleanly onto the trackside platform via an interior/vestibule slope OR flush trackside level — wait: keeping the main station building floor flush at `y = 0.04 m` on `+Z` Station Street and connecting to the `-Z` `y = 0.56 m` raised platform via two crisp `1.8 m` sloped side walkways keeps EVERY doorway step-free!)**:
    - Better yet: set the raised platform deck at `y = 0.48 m` (`-Z`), with gentle walkable sloped ramps at the east & west ends (`-10.0..-8.2` and `+8.2..+10.0`), AND put a centered wide `3`-step sloped stone stoop (`+Z`, `y = 0.00..0.48 m`) up to the main Station Street door (`x = -3.8..-2.2`) so the entire station interior & platform share ONE continuous `y = 0.48 m` walkable floor!
    - Inside: flagged stone floor, timber-and-glass ticket window & parcel counter along the east partition, potbelly iron coal stove with flue, oak waiting benches, and blank interior timetable board (`sign_panel` 3).
- **East Dressed-Stone Loading Dock & Timber Swivel Jib Crane (`x = +2.0..+8.2`, `z = -4.8..+2.8`)**:
  - Proves the lore (*"the line was laid for the stone"*): a heavy dressed-limestone freight loading dock (`y = 0.48..1.10 m`) stocked with strapped cut-limestone ashlar blocks awaiting flatcars, served by a towering **`7.55 m` hand-cranked heavy-timber & wrought-iron quarry jib crane** with iron winding gear, chain hook, and diagonal mast stays!

## Signs (blank)
- `sign_panel` 1: `3.40 × 0.44 m` forest-green-framed station nameboard centered over the `+Z` Station Street entrance gable (`y = 3.68 m`).
- `sign_panel` 2: `2.80 × 0.48 m` freestanding trackside running-in station nameboard on twin cast-iron posts at the west end of the `-Z` platform.
- `sign_panel` 3: `1.20 × 0.85 m` framed blank timetable notice board mounted beside the `+Z` waiting-room doorway.

## Parts and checks
- **2 parts**: `stanehollow_station` (visual mesh) + `solid-colonly` (station walls with open front & platform doors, platform & sloped ramps, freight dock, jib crane mast, canopy posts & roof).
- **Views to check**: front (`+Z`) Station Street quarry-stone depot with gable porch & blank nameboard, stepped entry ramp, paired chimneys, and east stone-loading dock with `7.55 m` timber-and-iron jib crane & stacked ashlar blocks; back (`-Z`) trackside platform, bracketed canopy with cream valance, Victorian platform lamps, waiting bench, running-in station nameboard, and crane overhanging the branch track.
