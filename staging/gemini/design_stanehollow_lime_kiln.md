# Stanehollow Quarry Lime Kiln (`stanehollow_lime_kiln`)

## Already there
- **Existing models (`mods/base/models/`)**:
  - `stone_*` (13): `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall` (Quarrymen's Institute), `stone_manse`, `stone_office` (quarry company office), `stone_post_office`, `stone_privy`, `stone_pub` (The Feathers and Wedge), `stone_wagon`.
  - `stanehollow_*` (9): `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_schoolhouse`, `stanehollow_store` (HOLD), `stanehollow_tea_hut`, `stanehollow_village_hall`.
  - `quarry_*` (11): `quarry_crusher`, `quarry_fence`, `quarry_gates`, `quarry_lorry`, `quarry_magazine`, `quarry_platform`, `quarry_shed`, `quarry_shelter`, `quarry_sign`, `quarry_slip`, `quarry_workshop`.
- **Lore (`mods/base/lore/city.md:645-672`)**: Stanehollow is a limestone quarry village worked by the Merrock family's Stanehollow Stone Company since the 1790s–1850s; waste stone was abundant and built into dry-stone walls, cottages, and quarry works around the Old Hole and Station Street. No lime kiln exists yet.

## Why it exists
An 1864 twin-pot battered quarry-limestone draw kiln and attached lime-packer's shed that burned waste limestone spalls from the Merrock pit into builder's quicklime and agricultural lime. Sits at the edge of the quarry workings or Station Street siding as an unmistakable industrial landmark bridging the village stone craft and the pit.

## Size and layout
- **Overall bounds**: ~`13.6 × 10.6 × 9.5 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` front draw-shed loading apron, `-Z` rear charging stair & quarry side.
- **Twin-pot draw kiln (west/center, `x = -6.2..+0.8`, `z = -3.8..+1.8`)**:
  - Lower stone draw-arch base (`y = 0.00..3.10 m`): three massive buttressed quarry-limestone piers framing two deep red-brick-lined arched draw-eyes (`1.40 m` wide × `2.50 m` clear crown) with iron grate draw-bars, soot-darkened hearth chambers, spilled quicklime mounds, and iron tie-rod star plates along the lintel band.
  - Battered kiln stack (`y = 3.10..6.20 m`): smooth tapered coursed limestone prism (`7.0 × 5.6 m` base tapering to `5.6 × 4.4 m` top), dressed limestone coping (`y = 6.20..6.45 m`), dry-stone parapet rim (`y = 6.45..7.25 m`) around twin recessed brick pot mouths, and a rear-west tapered firebrick draft chimney with iron hoops rising to `y = 9.45 m`.
- **Front timber-and-slate draw-shed canopy (`x = -6.4..+1.0`, `z = +1.8..+4.9`)**:
  - Flagged stone apron (`y = 0.04 m`), four heavy timber posts on stone plinth pads with diagonal knee braces, and a Welsh-slate lean-to roof sloping from `y = 4.35 m` to `3.15 m` (`3.0+ m` clear headroom) keeping rain off drawn quicklime. Shelters an iron-banded wooden quarry wheelbarrow with lime and a sack-weighing scale.
- **Walkable east lime-packer's shed (`x = +0.8..+6.4`, `z = -2.0..+2.8`)**:
  - Coursed grey limestone shed with dressed quoins and Welsh-slate gable roof (eaves `3.30 m`, ridge `4.65 m`), flush flagged floor (`y = 0.04 m`).
  - **Door**: open `1.60 × 2.35 m` timber double-leaf doorway on `+Z` (`x = +2.4..+4.0`) with weathered doors pinned open on wrought-iron strap hinges.
  - **Interior**: timber duckboards stacked with canvas lime sacks, tally desk with blank ledger and lantern, stone-lintel mullioned windows on `+Z` and `+X`.
- **Walkable rear two-flight charging stair (`z = -5.0..-2.6`)**:
  - Braced timber trestle stair (`1.20 m` clear width, `0.95 m` handrails, continuous ramp colliders) ascending from ground (`x = +6.4, z = -3.4`) to a `y = 3.10 m` mid-landing (`x = +1.2`) and west along the rear (`-Z`) to the `y = 6.20 m` upper charging deck & stone parapet gate, with an iron quarry tipping tub parked at the pot rim.

## Signs (blank)
- `sign_panel` 1: `2.60 × 0.34 m` painted timber fascia board centered on the front draw-shed eave (`z = +4.96`, `y = 3.18..3.52`).
- `sign_panel` 2: `0.95 × 0.32 m` timber notice board mounted beside the lime-packer's shed door (`+Z` face).

## Parts and checks
- **2 parts**: `stanehollow_lime_kiln` (visual mesh) + `solid-colonly` (box/prism/ramp colliders with open draw-eyes, walkable packer's shed, and walkable two-flight charging stair).
- **Views to check**: front (`+Z`) draw-shed overhang, twin arched brick draw-eyes, lime-packer's shed doorway & gable, and blank fascia sign; back (`-Z`) battered kiln masonry, tapered firebrick chimney, and grounded two-flight timber trestle charging stair.
